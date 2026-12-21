# Campus Desk
Hostel and student-services helpdesk • Review 2 prototype

A student can ask a question, review the suggested category, submit a complaint and check its status by ID. The Flask server stores tickets in a local SQLite database. The web interface uses HTML, CSS and JavaScript.

## Run on Windows
Install Python 3.10+ and Git. Open PowerShell in this folder.

```powershell
git --no-pager log --oneline
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000 and stop the server with Ctrl+C.

## Try the review example
1. Click **Wi-Fi issue** to ask about a connection problem.
2. Enter **Block A, Room 205** and click **Register complaint**.
3. Save the ID (CD101 on an empty database). The IT support ticket starts as Pending.
4. Refresh, type the ID under **Track a ticket** and click **Check status**.
5. Ask an unrelated question to see the fallback to student services.

## Implementation
- POST /api/ask matches keywords to sample guidance. No API key is required.
- POST /api/tickets validates the description, category and location, then records the responsible team. It does not notify staff.
- GET /api/tickets/CD101 reads a saved status without returning room details.

Run `.\.venv\Scripts\python.exe -m unittest -v` to test against temporary databases.

## Scope
Use fictional data on localhost. Anyone with an ID can check a ticket. The sample FAQ is not official campus policy. Login, staff updates, approved document retrieval and Gemini-generated answers are future work.
