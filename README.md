# People Ops

> Project #76 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A small HR system: employee records, payroll totals, leave requests with a day count and an approve/reject workflow.

## Features

- Employee directory with department, role and salary
- Payroll total and headcount
- Leave requests with automatic day count
- Approve or reject leave
- Employee profile with leave history

## Run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Data is stored in `app.db` (SQLite) next to the code.

## Routes

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Dashboard |
| GET | `/t/employees/` | List Employees |
| GET/POST | `/t/employees/new` | Create Employee |
| GET/POST | `/t/employees/<id>/edit` | Edit Employee |
| POST | `/t/employees/<id>/delete` | Delete Employee |
| GET | `/t/leave_requests/` | List Leave requests |
| GET/POST | `/t/leave_requests/new` | Create Leave request |
| GET/POST | `/t/leave_requests/<id>/edit` | Edit Leave request |
| POST | `/t/leave_requests/<id>/delete` | Delete Leave request |
| GET | `/employees/<id>` | Employee profile |
| POST | `/leave/<id>/decide` | Approve or reject |

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `app.py` | App spec, custom routes and business rules |
| `kit.py` | Shared dashboard, CRUD screens, validation and UI |
| `test_app.py` | Tests |
| `requirements.txt` | Flask |

## How it works

Leave days are calculated from the start and end dates with a small pure function. Approving or rejecting only changes the request status, so the employee record stays untouched.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 4: Full Stack & Impact.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/hr-management)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t hr-management .
docker run -p 8000:8000 -e PORT=8000 hr-management
```
