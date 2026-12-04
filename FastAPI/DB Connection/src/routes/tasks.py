from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.crud import task as task_crud
from src.db.connection import get_db
from src.schemas.task import TaskCreate, TaskResponse, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    db: sqlite3.Connection = Depends(get_db),
) -> TaskResponse:
    try:
        return task_crud.create_task(db, payload)
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {payload.user_id} does not exist.",
        ) from exc


@router.get("", response_model=list[TaskResponse])
def list_tasks(
    user_id: int | None = Query(default=None, gt=0),
    db: sqlite3.Connection = Depends(get_db),
) -> list[TaskResponse]:
    return task_crud.list_tasks(db, user_id=user_id)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    db: sqlite3.Connection = Depends(get_db),
) -> TaskResponse:
    task = task_crud.get_task(db, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found.",
        )
    return task


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    db: sqlite3.Connection = Depends(get_db),
) -> TaskResponse:
    task = task_crud.update_task(db, task_id, payload)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found.",
        )
    return task


@router.patch("/{task_id}/toggle", response_model=TaskResponse)
def toggle_task(
    task_id: int,
    db: sqlite3.Connection = Depends(get_db),
) -> TaskResponse:
    task = task_crud.toggle_task(db, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found.",
        )
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: sqlite3.Connection = Depends(get_db),
) -> None:
    if not task_crud.delete_task(db, task_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found.",
        )
