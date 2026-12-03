from __future__ import annotations

import sqlite3

from src.schemas.user import UserCreate, UserResponse, UserUpdate


def _row_to_user(row: sqlite3.Row) -> UserResponse:
    return UserResponse(**dict(row))


def create_user(db: sqlite3.Connection, payload: UserCreate) -> UserResponse:
    cursor = db.execute(
        "INSERT INTO users (name, email) VALUES (?, ?)",
        (payload.name, payload.email),
    )
    row = db.execute(
        "SELECT id, name, email, created_at FROM users WHERE id = ?",
        (cursor.lastrowid,),
    ).fetchone()
    return _row_to_user(row)


def list_users(db: sqlite3.Connection) -> list[UserResponse]:
    rows = db.execute(
        "SELECT id, name, email, created_at FROM users ORDER BY id ASC"
    ).fetchall()
    return [_row_to_user(row) for row in rows]


def get_user(db: sqlite3.Connection, user_id: int) -> UserResponse | None:
    row = db.execute(
        "SELECT id, name, email, created_at FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    if row is None:
        return None
    return _row_to_user(row)


def update_user(
    db: sqlite3.Connection,
    user_id: int,
    payload: UserUpdate,
) -> UserResponse | None:
    fields: list[str] = []
    values: list[str | int] = []

    if payload.name is not None:
        fields.append("name = ?")
        values.append(payload.name)
    if payload.email is not None:
        fields.append("email = ?")
        values.append(payload.email)

    if not fields:
        return get_user(db, user_id)

    values.append(user_id)
    cursor = db.execute(
        f"UPDATE users SET {', '.join(fields)} WHERE id = ?",
        tuple(values),
    )
    if cursor.rowcount == 0:
        return None
    return get_user(db, user_id)


def delete_user(db: sqlite3.Connection, user_id: int) -> bool:
    cursor = db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    return cursor.rowcount > 0
