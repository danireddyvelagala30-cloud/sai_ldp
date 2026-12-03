from __future__ import annotations

import sqlite3

from src.schemas.task import TaskCreate, TaskResponse, TaskUpdate


def _row_to_task(row: sqlite3.Row) -> TaskResponse:
    return TaskResponse(
        id=row["id"],
        user_id=row["user_id"],
        title=row["title"],
        completed=bool(row["completed"]),
        created_at=row["created_at"],
    )


def create_task(db: sqlite3.Connection, payload: TaskCreate) -> TaskResponse:
    cursor = db.execute(
        "INSERT INTO tasks (user_id, title) VALUES (?, ?)",
        (payload.user_id, payload.title),
    )
    row = db.execute(
        "SELECT id, user_id, title, completed, created_at FROM tasks WHERE id = ?",
        (cursor.lastrowid,),
    ).fetchone()
    return _row_to_task(row)


def list_tasks(
    db: sqlite3.Connection,
    user_id: int | None = None,
) -> list[TaskResponse]:
    if user_id is not None:
        rows = db.execute(
            "SELECT id, user_id, title, completed, created_at "
            "FROM tasks WHERE user_id = ? ORDER BY id ASC",
            (user_id,),
        ).fetchall()
    else:
        rows = db.execute(
            "SELECT id, user_id, title, completed, created_at FROM tasks ORDER BY id ASC"
        ).fetchall()
    return [_row_to_task(row) for row in rows]


def get_task(db: sqlite3.Connection, task_id: int) -> TaskResponse | None:
    row = db.execute(
        "SELECT id, user_id, title, completed, created_at FROM tasks WHERE id = ?",
        (task_id,),
    ).fetchone()
    if row is None:
        return None
    return _row_to_task(row)


def update_task(
    db: sqlite3.Connection,
    task_id: int,
    payload: TaskUpdate,
) -> TaskResponse | None:
    fields: list[str] = []
    values: list[str | int] = []

    if payload.title is not None:
        fields.append("title = ?")
        values.append(payload.title)
    if payload.completed is not None:
        fields.append("completed = ?")
        values.append(int(payload.completed))

    if not fields:
        return get_task(db, task_id)

    values.append(task_id)
    cursor = db.execute(
        f"UPDATE tasks SET {', '.join(fields)} WHERE id = ?",
        tuple(values),
    )
    if cursor.rowcount == 0:
        return None
    return get_task(db, task_id)


def toggle_task(db: sqlite3.Connection, task_id: int) -> TaskResponse | None:
    cursor = db.execute(
        "UPDATE tasks SET completed = CASE WHEN completed = 0 THEN 1 ELSE 0 END WHERE id = ?",
        (task_id,),
    )
    if cursor.rowcount == 0:
        return None
    return get_task(db, task_id)


def delete_task(db: sqlite3.Connection, task_id: int) -> bool:
    cursor = db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    return cursor.rowcount > 0
