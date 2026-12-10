from fastapi.testclient import TestClient
import pytest

from app.main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_tasks.db"
    monkeypatch.setenv("TASKS_DB_PATH", str(db_file))
    with TestClient(app) as test_client:
        yield test_client


def test_health_and_dashboard(client: TestClient) -> None:
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}

    page = client.get("/")
    assert page.status_code == 200
    assert "Real-Time Task Manager" in page.text


def test_crud_lifecycle(client: TestClient) -> None:
    create_res = client.post(
        "/tasks",
        json={"title": "Buy milk", "description": "2 liters", "completed": False},
    )
    assert create_res.status_code == 201
    created = create_res.json()
    task_id = created["id"]
    assert created["title"] == "Buy milk"
    assert created["description"] == "2 liters"
    assert created["completed"] is False

    list_res = client.get("/tasks")
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

    get_res = client.get(f"/tasks/{task_id}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == task_id

    put_res = client.put(
        f"/tasks/{task_id}",
        json={"title": "Buy oat milk", "description": "1 carton", "completed": True},
    )
    assert put_res.status_code == 200
    assert put_res.json()["title"] == "Buy oat milk"
    assert put_res.json()["completed"] is True

    assert len(client.get("/tasks?completed=true").json()) == 1
    assert len(client.get("/tasks?completed=false").json()) == 0

    patch_res = client.patch(f"/tasks/{task_id}", json={"completed": False})
    assert patch_res.status_code == 200
    assert patch_res.json()["title"] == "Buy oat milk"
    assert patch_res.json()["completed"] is False

    delete_res = client.delete(f"/tasks/{task_id}")
    assert delete_res.status_code == 200
    assert delete_res.json() == {"message": "Task deleted", "id": task_id}

    missing_res = client.get(f"/tasks/{task_id}")
    assert missing_res.status_code == 404


def test_not_found_and_validation_errors(client: TestClient) -> None:
    assert client.get("/tasks/999").status_code == 404
    assert client.put("/tasks/999", json={"title": "X"}).status_code == 404
    assert client.patch("/tasks/999", json={"completed": True}).status_code == 404
    assert client.delete("/tasks/999").status_code == 404

    invalid_res = client.post("/tasks", json={"title": ""})
    assert invalid_res.status_code == 422


def test_realtime_websocket_broadcasts(client: TestClient) -> None:
    with client.websocket_connect("/ws/tasks") as ws:
        initial = ws.receive_json()
        assert initial == {"event": "connected", "data": []}

        create_res = client.post("/tasks", json={"title": "Live task"})
        assert create_res.status_code == 201
        task_id = create_res.json()["id"]

        created_event = ws.receive_json()
        assert created_event["event"] == "task_created"
        assert created_event["data"]["id"] == task_id
        assert created_event["data"]["title"] == "Live task"

        patch_res = client.patch(f"/tasks/{task_id}", json={"completed": True})
        assert patch_res.status_code == 200

        updated_event = ws.receive_json()
        assert updated_event["event"] == "task_updated"
        assert updated_event["data"]["completed"] is True

        del_res = client.delete(f"/tasks/{task_id}")
        assert del_res.status_code == 200

        deleted_event = ws.receive_json()
        assert deleted_event == {"event": "task_deleted", "data": {"id": task_id}}
