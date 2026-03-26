# Task Management API + CLI

A simple task manager I built using Django and Django REST Framework. It exposes a REST API and comes with a small CLI tool so you can manage tasks straight from the terminal without touching a browser.

## Project Structure
```
task-manager/
├── core/               # project settings & main URLs
│   ├── settings.py
│   └── urls.py
├── tasks/              # the tasks app
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
├── cli.py              # terminal interface
├── manage.py
├── requirements.txt
└── README.md
```

## Getting Started
```bash
# create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# install dependencies
pip install -r requirements.txt

# run migrations
python manage.py migrate

# start the server
python manage.py runserver
```

Once running, the API is at `http://127.0.0.1:8000/api/`

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/tasks/` | get all tasks |
| GET | `/api/tasks/?status=pending` | filter by status |
| GET | `/api/tasks/?priority=high` | filter by priority |
| GET | `/api/tasks/<id>/` | get one task |
| POST | `/api/tasks/` | create a task |
| PUT | `/api/tasks/<id>/` | full update |
| PATCH | `/api/tasks/<id>/` | partial update |
| PATCH | `/api/tasks/<id>/complete/` | mark as completed |
| PATCH | `/api/tasks/<id>/incomplete/` | mark back as pending |
| DELETE | `/api/tasks/<id>/` | delete it |

### Task Fields

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `title` | string | yes | can't be blank |
| `description` | string | no | defaults to empty |
| `status` | string | no | `pending`, `in_progress`, `completed` |
| `priority` | string | no | `low`, `medium`, `high` |
| `due_date` | date | no | `YYYY-MM-DD` |
| `created_at` | datetime | auto | read-only, set on creation |

### curl Examples
```bash
# create a task
curl -X POST http://127.0.0.1:8000/api/tasks/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Fix login bug", "priority": "high", "due_date": "2026-03-30"}'

# list everything
curl http://127.0.0.1:8000/api/tasks/

# filter by status and priority
curl "http://127.0.0.1:8000/api/tasks/?status=pending&priority=high"

# update just the status
curl -X PATCH http://127.0.0.1:8000/api/tasks/1/ \
  -H "Content-Type: application/json" \
  -d '{"status": "in_progress"}'

# mark as done
curl -X PATCH http://127.0.0.1:8000/api/tasks/1/complete/

# delete
curl -X DELETE http://127.0.0.1:8000/api/tasks/1/
```

---

## CLI Usage

Make sure the server is running first, then you can use `cli.py` directly:
```bash
# see all tasks
python cli.py list

# filter down
python cli.py list --status pending
python cli.py list --priority high

# look up a specific task
python cli.py get 1

# create tasks
python cli.py create --title "Fix login bug" --priority high --due-date 2026-03-30
python cli.py create --title "Write docs" --description "Update API docs" --status in_progress

# update a task
python cli.py update 1 --status in_progress
python cli.py update 1 --title "New title" --priority low

# mark complete or reopen
python cli.py complete 1
python cli.py incomplete 1

# delete
python cli.py delete 1
```

---

## A Few Notes

- Uses SQLite by default — no setup needed, data lives in `db.sqlite3`
- The CLI talks to the API over HTTP, so the server needs to be running
- No auth — this is meant for local use only
- `created_at` is set automatically in UTC and can't be changed