from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from src.db.connection import db_context
from src.db.init_db import init_db
from src.main import app


class TestDatabaseConnectionAndCRUD(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self._tmp_dir.name) / "test.db")
        self._prev_db_path = os.environ.get("DB_PATH")
        os.environ["DB_PATH"] = self.db_path
        init_db(self.db_path)
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.client.close()
        if self._prev_db_path is None:
            os.environ.pop("DB_PATH", None)
        else:
            os.environ["DB_PATH"] = self._prev_db_path
        self._tmp_dir.cleanup()

    def test_db_health_check(self) -> None:
        response = self.client.get("/health/db")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "database": "connected"})

    def test_db_context_rollback_on_exception(self) -> None:
        with self.assertRaises(RuntimeError):
            with db_context(self.db_path) as conn:
                conn.execute(
                    "INSERT INTO users (name, email) VALUES (?, ?)",
                    ("Rollback User", "rollback@example.com"),
                )
                raise RuntimeError("boom")

        with db_context(self.db_path) as conn:
            row = conn.execute(
                "SELECT id FROM users WHERE email = ?", ("rollback@example.com",)
            ).fetchone()
            self.assertIsNone(row)

    def test_user_full_crud_and_conflicts(self) -> None:
        created = self.client.post(
            "/users",
            json={"name": "Srini", "email": "srini@example.com"},
        )
        self.assertEqual(created.status_code, 201)
        user = created.json()
        user_id = user["id"]

        duplicate = self.client.post(
            "/users",
            json={"name": "Srini 2", "email": "srini@example.com"},
        )
        self.assertEqual(duplicate.status_code, 409)

        fetched = self.client.get(f"/users/{user_id}")
        self.assertEqual(fetched.status_code, 200)
        self.assertEqual(fetched.json()["name"], "Srini")

        listed = self.client.get("/users")
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(len(listed.json()), 1)

        updated = self.client.patch(
            f"/users/{user_id}",
            json={"name": "Srini Updated"},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json()["name"], "Srini Updated")
        self.assertEqual(updated.json()["email"], "srini@example.com")

        deleted = self.client.delete(f"/users/{user_id}")
        self.assertEqual(deleted.status_code, 204)

        missing = self.client.get(f"/users/{user_id}")
        self.assertEqual(missing.status_code, 404)

    def test_task_full_crud_and_cascade_delete(self) -> None:
        missing_user_task = self.client.post(
            "/tasks",
            json={"user_id": 999, "title": "Orphan task"},
        )
        self.assertEqual(missing_user_task.status_code, 404)

        user_id = self.client.post(
            "/users",
            json={"name": "Ada", "email": "ada@example.com"},
        ).json()["id"]

        task_1 = self.client.post(
            "/tasks",
            json={"user_id": user_id, "title": "Learn FastAPI get_db"},
        )
        self.assertEqual(task_1.status_code, 201)
        task_1_id = task_1.json()["id"]

        task_2 = self.client.post(
            "/tasks",
            json={"user_id": user_id, "title": "Practice CRUD"},
        )
        self.assertEqual(task_2.status_code, 201)
        task_2_id = task_2.json()["id"]

        fetched = self.client.get(f"/tasks/{task_1_id}")
        self.assertEqual(fetched.status_code, 200)
        self.assertFalse(fetched.json()["completed"])

        user_tasks = self.client.get(f"/users/{user_id}/tasks")
        self.assertEqual(user_tasks.status_code, 200)
        self.assertEqual(len(user_tasks.json()), 2)

        updated = self.client.patch(
            f"/tasks/{task_1_id}",
            json={"title": "Master FastAPI get_db", "completed": True},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json()["title"], "Master FastAPI get_db")
        self.assertTrue(updated.json()["completed"])

        toggled = self.client.patch(f"/tasks/{task_1_id}/toggle")
        self.assertEqual(toggled.status_code, 200)
        self.assertFalse(toggled.json()["completed"])

        deleted_task = self.client.delete(f"/tasks/{task_2_id}")
        self.assertEqual(deleted_task.status_code, 204)
        self.assertEqual(self.client.get(f"/tasks/{task_2_id}").status_code, 404)

        deleted_user = self.client.delete(f"/users/{user_id}")
        self.assertEqual(deleted_user.status_code, 204)
        self.assertEqual(self.client.get("/tasks").json(), [])


if __name__ == "__main__":
    unittest.main()
