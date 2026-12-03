from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, HTTPException, status

from src.crud import task as task_crud
from src.crud import user as user_crud
from src.db.connection import get_db
from src.schemas.task import TaskResponse
from src.schemas.user import UserCreate, UserResponse, UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: UserCreate,
    db: sqlite3.Connection = Depends(get_db),
) -> UserResponse:
    try:
        return user_crud.create_user(db, payload)
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A user with email '{payload.email}' already exists.",
        ) from exc


@router.get("", response_model=list[UserResponse])
def list_users(db: sqlite3.Connection = Depends(get_db)) -> list[UserResponse]:
    return user_crud.list_users(db)


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: sqlite3.Connection = Depends(get_db),
) -> UserResponse:
    user = user_crud.get_user(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found.",
        )
    return user


@router.get("/{user_id}/tasks", response_model=list[TaskResponse])
def list_user_tasks(
    user_id: int,
    db: sqlite3.Connection = Depends(get_db),
) -> list[TaskResponse]:
    if user_crud.get_user(db, user_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found.",
        )
    return task_crud.list_tasks(db, user_id=user_id)


@router.patch("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    payload: UserUpdate,
    db: sqlite3.Connection = Depends(get_db),
) -> UserResponse:
    try:
        user = user_crud.update_user(db, user_id, payload)
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A user with email '{payload.email}' already exists.",
        ) from exc

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found.",
        )
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    db: sqlite3.Connection = Depends(get_db),
) -> None:
    if not user_crud.delete_user(db, user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found.",
        )
