from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect, status
from fastapi.responses import FileResponse

from app.database import create_task, delete_task, get_task, init_db, list_tasks, update_task
from app.schemas import DeleteResponse, TaskCreate, TaskPatch, TaskResponse, TaskUpdate
from app.websocket import ConnectionManager

STATIC_DIR = Path(__file__).resolve().parent / "static"
manager = ConnectionManager()


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Real-Time Task Manager API",
    description="Basic FastAPI CRUD example with SQLite persistence and WebSocket live updates.",
    version="1.0.0",
    lifespan=lifespan,
)


def _get_task_or_404(task_id: int) -> dict:
    task = get_task(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found",
        )
    return task


@app.get("/", include_in_schema=False)
async def serve_dashboard() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Tasks"],
)
async def create_task_endpoint(payload: TaskCreate) -> dict:
    task = create_task(
        title=payload.title,
        description=payload.description,
        completed=payload.completed,
    )
    await manager.broadcast("task_created", task)
    return task


@app.get("/tasks", response_model=list[TaskResponse], tags=["Tasks"])
async def list_tasks_endpoint(
    completed: bool | None = Query(default=None, description="Filter by completion status"),
) -> list[dict]:
    return list_tasks(completed=completed)


@app.get("/tasks/{task_id}", response_model=TaskResponse, tags=["Tasks"])
async def get_task_endpoint(task_id: int) -> dict:
    return _get_task_or_404(task_id)


@app.put("/tasks/{task_id}", response_model=TaskResponse, tags=["Tasks"])
async def replace_task_endpoint(task_id: int, payload: TaskUpdate) -> dict:
    updated = update_task(
        task_id,
        title=payload.title,
        description=payload.description,
        completed=payload.completed,
    )
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found",
        )
    await manager.broadcast("task_updated", updated)
    return updated


@app.patch("/tasks/{task_id}", response_model=TaskResponse, tags=["Tasks"])
async def patch_task_endpoint(task_id: int, payload: TaskPatch) -> dict:
    existing = _get_task_or_404(task_id)
    changes = payload.model_dump(exclude_unset=True)
    updated = update_task(
        task_id,
        title=changes.get("title", existing["title"]),
        description=changes["description"] if "description" in changes else existing["description"],
        completed=changes.get("completed", existing["completed"]),
    )
    await manager.broadcast("task_updated", updated)
    return updated


@app.delete("/tasks/{task_id}", response_model=DeleteResponse, tags=["Tasks"])
async def delete_task_endpoint(task_id: int) -> dict:
    deleted = delete_task(task_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found",
        )
    payload = {"message": "Task deleted", "id": task_id}
    await manager.broadcast("task_deleted", {"id": task_id})
    return payload


@app.websocket("/ws/tasks")
async def tasks_websocket(websocket: WebSocket) -> None:
    await manager.connect(websocket)
    try:
        await websocket.send_json({"event": "connected", "data": list_tasks()})
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
