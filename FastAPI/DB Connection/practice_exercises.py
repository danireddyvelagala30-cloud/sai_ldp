from __future__ import annotations

import tempfile
from pathlib import Path

from src.db.connection import create_connection, db_context
from src.db.init_db import init_db


def exercise_1_verify_connection(db_path: str) -> None:
    conn = create_connection(db_path)
    try:
        ping = conn.execute("SELECT 1 AS ok").fetchone()["ok"]
        fk_enabled = conn.execute("PRAGMA foreign_keys").fetchone()[0]
        assert ping == 1, "Expected SELECT 1 to return 1"
        assert fk_enabled == 1, "Expected PRAGMA foreign_keys to be enabled (1)"
        print("[PASS] Exercise 1: Connection, row_factory, and PRAGMA foreign_keys verified.")
    finally:
        conn.close()


def exercise_2_transaction_rollback(db_path: str) -> None:
    try:
        with db_context(db_path) as conn:
            conn.execute(
                "INSERT INTO users (name, email) VALUES (?, ?)",
                ("Temp User", "temp@example.com"),
            )
            raise RuntimeError("Simulated mid-transaction failure")
    except RuntimeError:
        pass

    with db_context(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE email = ?", ("temp@example.com",)
        ).fetchone()
        assert row is None, "Transaction should have rolled back!"
    print("[PASS] Exercise 2: Transaction rollback verified.")


def exercise_3_parameterized_search(db_path: str) -> list[dict]:
    with db_context(db_path) as conn:
        conn.execute(
            "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)",
            ("Alice", "alice@example.com"),
        )
        conn.execute(
            "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)",
            ("Bob", "bob@example.com"),
        )

        search_term = "%ali%"
        rows = conn.execute(
            "SELECT id, name, email FROM users WHERE LOWER(name) LIKE LOWER(?)",
            (search_term,),
        ).fetchall()
        results = [dict(row) for row in rows]
        assert len(results) == 1 and results[0]["name"] == "Alice"
        print("[PASS] Exercise 3: Parameterized search returned:", results)
        return results


def exercise_4_join_users_and_tasks(db_path: str) -> list[dict]:
    with db_context(db_path) as conn:
        alice = conn.execute(
            "SELECT id FROM users WHERE email = ?", ("alice@example.com",)
        ).fetchone()
        assert alice is not None
        conn.execute(
            "INSERT INTO tasks (user_id, title) VALUES (?, ?)",
            (alice["id"], "Practice FastAPI DB connections"),
        )
        rows = conn.execute(
            """
            SELECT u.name AS user_name, t.title AS task_title, t.completed
            FROM tasks t
            INNER JOIN users u ON u.id = t.user_id
            WHERE u.id = ?
            """,
            (alice["id"],),
        ).fetchall()
        results = [dict(row) for row in rows]
        assert len(results) >= 1
        print("[PASS] Exercise 4: JOIN query returned:", results)
        return results


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp_dir:
        sample_db = str(Path(tmp_dir) / "drills.db")
        init_db(sample_db)
        exercise_1_verify_connection(sample_db)
        exercise_2_transaction_rollback(sample_db)
        exercise_3_parameterized_search(sample_db)
        exercise_4_join_users_and_tasks(sample_db)
        print("\nAll DB connection practice drills passed!")


if __name__ == "__main__":
    main()
