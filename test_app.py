import tempfile
import unittest
from pathlib import Path
from app import app


class CampusTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        old = app.config["DATABASE"]
        self.addCleanup(app.config.update, DATABASE=old)
        app.config["DATABASE"] = Path(directory.name) / "test.sqlite3"
        self.client = app.test_client()

    def test_wifi(self):
        reply = self.client.post("/api/ask", json={"question": "Wi-Fi is not working"}).json
        self.assertEqual(reply["category"], "Wi-Fi")

    def test_unknown(self):
        reply = self.client.post("/api/ask", json={"question": "When is convocation?"}).json
        self.assertEqual(reply["category"], "Other")

    def test_registration_and_lookup(self):
        for code in ["CD101", "CD102"]:
            response = self.client.post("/api/tickets", json={
                "category": "Wi-Fi", "location": "Block A, Room 205", "description": "Can't connect"})
            self.assertEqual(response.status_code, 201)
            self.assertEqual(response.json["code"], code)
            lookup = self.client.get("/api/tickets/" + code.lower()).json
            self.assertEqual(lookup["status"], "Pending")
            self.assertEqual(lookup["team"], "IT support")
            self.assertNotIn("location", lookup)

    def test_invalid_input(self):
        self.assertEqual(self.client.post("/api/tickets", json={}).status_code, 400)
        self.assertEqual(self.client.get("/api/tickets/CD999").status_code, 404)
        self.assertEqual(self.client.get("/api/tickets/abc").status_code, 400)
