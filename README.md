<<<<<<< HEAD
# AgriSmart — Smart Agriculture Management System

A redesigned account-free, local Streamlit application for managing crops, irrigation, fertilizer, harvest sales and farm expenses. It uses Python and SQLite, with Docker Compose and three-member GitHub collaboration.

## Quick preview on Windows (no GitHub or Docker required)

1. Extract the complete ZIP to a fresh folder and open that folder in VS Code.
2. In the VS Code PowerShell terminal, verify Python 3.12 is installed (`py -3.12 --version`). Install it if needed.
3. Run:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

If using macOS/Linux, use `python3 -m venv .venv` and `.venv/bin/python` instead. Open http://localhost:8501. No login or configuration is needed. The first view has no records; click **Load sample farm** near the top of Overview to preview fictional dashboard data. The sidebar identifies sample mode. Clear the sample farm via the sidebar confirmation before entering real records. Clearing sample data deletes all records in that sample database, including changes, and is irreversible. It cannot reset a real non-sample database. To stop the development server, press Ctrl+C in Terminal.

## Features and rules

- Overview: active crops, cultivated acres, revenue, completed activity costs + other expenses, net recorded profit, monthly chart, task list and crop distribution.
- Crop management: add, edit, filter, delete, export CSV. Crops with linked tasks or harvests cannot be deleted first.
- Irrigation: schedule water quantity in litres, track status, cost, and notes. Complete a task to include its cost in farm spending.
- Fertilizer: schedule fertilizer quantity in kg, status and cost.
- Harvest & sales: record sold quantities in kg and price per kg, automatically calculate revenue.
- Expenses: record labour, seeds, electricity, equipment, transport, maintenance and other costs. Do not add activity costs twice.
- SQLite data is created automatically. INR amounts are stored as integer paise. The dashboard is a summary of recorded transactions, not an accounting or investment system. Completed task costs are allocated to their scheduled date.
- All dates are local calendar dates. Sample records are fictional.
- Local workspace only; no authentication, cloud services or weather/IoT integrations. Don't expose through public tunnels or store sensitive personal data.

## Collaboration: one repository, three branches

The team lead creates a repository named agrismart initialized with a README, then invites the other two members via Settings → Collaborators. Do not push the full preview archive first. Each member uses their own GitHub account, extracts their assigned ZIP on their feature branch, reviews and contributes to their assigned files, then opens a PR. See the exact Windows PowerShell commands in the corresponding docs/ command file.

| Member | Role | Branch | Owns |
| --- | --- | --- | --- |
| 1 | Frontend | feature/frontend | frontend/, .streamlit/, docs/Member_1_Commands.txt |
| 2 | Backend and database | feature/backend-database | backend/, database/, docs/Member_2_Commands.txt |
| 3 | DevOps and testing | feature/devops | app.py, tests/, Dockerfile, compose.yaml, requirements.txt, README.md, TEAM_COMMANDS.md, .gitignore, .dockerignore, docs/Member_3_Commands.txt |

After all three PRs have been reviewed and merged, each member pulls main, builds, and runs the integrated application locally. The separate role packages do not run independently.

## Docker Compose (all three laptops)

Install and launch Docker Desktop. Clone/pull the merged repository, then run from its root:

```powershell
docker compose up -d --build
docker compose ps
docker compose logs app
docker images
docker ps
```

Open http://localhost:8501. Ordinary Python changes saved in VS Code are visible inside Docker through the read-only source bind mount; Streamlit uses polling and run-on-save. Rebuild if requirements or image settings change. Changes pushed to GitHub are not automatically pulled; each teammate runs `git pull origin main`.

To change host port:
```powershell
$env:HOST_PORT = "8080"
docker compose up -d
```
Open http://localhost:8080. To set it back, `Remove-Item Env:HOST_PORT` then `docker compose up -d`.

Stop:
```powershell
docker compose down
```

Never add `-v` unless you deliberately want to delete the SQLite volume. The direct Python run uses data/farm.db; Docker uses farm-data:/farm-data/farm.db. They are separate databases. Each laptop has its own local data; only code is synchronized through GitHub. The app binds to loopback on the host.

## Test and viva checklist

Run the automated tests:
```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```
With Streamlit installed, the UI smoke test is included. Without it, the test is skipped.

Manual full workflow:
1. Verify all six navigation items, empty states and load sample data.
2. Add a crop, edit growth status, filter its name and download CSV.
3. Schedule irrigation, then mark Completed; check pending count and recorded cost.
4. Schedule a fertilizer task, mark completed and confirm costs.
5. Record 10 kg at ₹50/kg and check revenue increases by ₹500.
6. Record ₹100 electricity expense and verify dashboard changes.
7. Try deleting a crop with related records: it should be blocked.
8. Restart Docker: check records persist.
9. Change a visible title in frontend/styles.py or frontend/crops.py, save in VS Code and check localhost reruns.
10. Show three individual PRs/commits and Docker on all three laptops.

## Architecture and interfaces

Streamlit frontend → Python farm_service → SQLite repository → database.
The frontend does not execute SQL; backend validates fields and performs calculations; database uses parameterized queries and foreign keys.
The crop table has one-to-many relationships with activities and harvests; expenses are separate farm-level records.
Backend functions: add_crop, edit_crop, crops, add_activity, activities, set_activity_status, add_harvest, harvests, add_expense, expenses, delete_record, dashboard, load_sample, clear_sample, is_sample, sample_available. See function signatures in backend/farm_service.py.
=======
# Smart-Agriculture-Management
>>>>>>> 340040b4b06a5c5e08a298ce4476000991a40c89
