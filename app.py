"""Campus Desk — local review prototype."""
import re
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, jsonify, request

app = Flask(__name__)
app.config.update(DATABASE=Path(__file__).with_name("campus.sqlite3"), MAX_CONTENT_LENGTH=8192)

# Sample guidance only. Replace with records approved by the university.
FAQ = [
    (r"\b(wi[ -]?fi|internet|network)\b", "Wi-Fi", "IT support",
     "Try reconnecting to the hostel network. If it still fails, report the issue with your block and room."),
    (r"\b(fan|light|electricity|power|tap|water|leak|plumbing)\b", "Maintenance", "Hostel maintenance",
     "Describe the fault and include the affected block and room so maintenance can locate it."),
    (r"\b(mess|breakfast|lunch|dinner|food)\b", "Mess", "Mess office",
     "Check the latest dining hall notice for meal times. I don’t have a verified schedule yet."),
    (r"\b(leave|outpass|permission)\b", "Leave", "Warden",
     "Please confirm the current leave procedure with your hostel warden."),
]
TEAMS = {category: team for _, category, team, _ in FAQ}
TEAMS["Other"] = "Student services"


def fields(*names):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = {}
    return [data[key].strip() if isinstance(data.get(key), str) else "" for key in names]


def database():
    db = sqlite3.connect(app.config["DATABASE"])
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT NOT NULL, location TEXT NOT NULL,
        description TEXT NOT NULL, team TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Pending',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )""")
    return db


@app.get("/")
def home():
    return app.send_static_file("index.html")


@app.post("/api/ask")
def ask():
    question, = fields("question")
    if not 3 <= len(question) <= 500:
        return jsonify(error="Enter a question of 3 to 500 characters."), 400
    for pattern, category, team, answer in FAQ:
        if re.search(pattern, question, re.I):
            return jsonify(category=category, team=team, answer=answer)
    return jsonify(category="Other", team=TEAMS["Other"],
                   answer="I don’t have a confirmed answer. You can send this to student services.")


@app.post("/api/tickets")
def create_ticket():
    category, location, description = fields("category", "location", "description")
    if category not in TEAMS or not 3 <= len(location) <= 80 or not 3 <= len(description) <= 500:
        return jsonify(error="Choose a category and enter a location and description (at least 3 characters each)."), 400
    with closing(database()) as db, db:
        cursor = db.execute(
            "INSERT INTO tickets(category, location, description, team) VALUES (?, ?, ?, ?)",
            (category, location, description, TEAMS[category]))
        code = f"CD{100 + cursor.lastrowid}"
    return jsonify(code=code, status="Pending", team=TEAMS[category], category=category), 201


@app.get("/api/tickets/<code>")
def track(code):
    code = code.upper()
    if not re.fullmatch(r"CD[1-9][0-9]{2,11}", code):
        return jsonify(error="Enter a ticket ID such as CD101."), 400
    with closing(database()) as db:
        row = db.execute("SELECT category, team, status FROM tickets WHERE id = ?",
                         (int(code[2:]) - 100,)).fetchone()
    if row is None:
        return jsonify(error="Ticket not found. Check the ID."), 404
    return jsonify(code=code, **dict(row))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
