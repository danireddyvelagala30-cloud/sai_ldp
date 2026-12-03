# FastAPI DB Connection & CRUD Practice (`src/` Layout)

## Folder Structure

```text
DB Connection/
├── src/
│   ├── __init__.py
│   ├── main.py              # FastAPI app, lifespan, and router registration
│   ├── core/
│   │   └── config.py        # Environment / DB_PATH configuration
│   ├── db/
│   │   ├── connection.py    # create_connection, db_context, get_db dependency
│   │   └── init_db.py       # init_db() schema creation (users & tasks)
│   ├── schemas/
│   │   ├── user.py          # UserCreate, UserUpdate, UserResponse
│   │   └── task.py          # TaskCreate, TaskUpdate, TaskResponse
│   ├── crud/
│   │   ├── user.py          # SQL CRUD operations for users
│   │   └── task.py          # SQL CRUD operations for tasks
│   └── routes/
│       ├── health.py        # GET /health/db
│       ├── users.py         # /users CRUD endpoints
│       └── tasks.py         # /tasks CRUD endpoints
├── tests/
│   └── test_app.py          # Integration tests for DB connection & full CRUD
├── practice_exercises.py    # Standalone DB connection & SQL drills
├── .env.example             # Sample DB_PATH env file
└── PRACTICE.md
```

## Quick Start

1. Start the FastAPI server and test CRUD endpoints interactively in Swagger UI (`http://127.0.0.1:8000/docs`):
   ```powershell
   python -m uvicorn src.main:app --reload
   ```

2. Run standalone DB drills:
   ```powershell
   python practice_exercises.py
   ```

3. Run all automated CRUD & DB tests:
   ```powershell
   python -m unittest discover -s tests -v
   ```

## Available CRUD Endpoints

### Health
- `GET /health/db` — Ping database (`SELECT 1`)

### Users
- `POST /users` — Create user
- `GET /users` — List all users
- `GET /users/{user_id}` — Get single user
- `GET /users/{user_id}/tasks` — List tasks belonging to a user
- `PATCH /users/{user_id}` — Update user (`name` / `email`)
- `DELETE /users/{user_id}` — Delete user (cascades to tasks)

### Tasks
- `POST /tasks` — Create task for a user
- `GET /tasks` — List tasks (optional `?user_id=` filter)
- `GET /tasks/{task_id}` — Get single task
- `PATCH /tasks/{task_id}` — Update task (`title` / `completed`)
- `PATCH /tasks/{task_id}/toggle` — Toggle `completed` status
- `DELETE /tasks/{task_id}` — Delete task
