from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, HTTPException, status

from src.db.connection import get_db

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/db")
def db_health(db: sqlite3.Connection = Depends(get_db)) -> dict[str, str]:
    value = db.execute("SELECT 1 AS ok").fetchone()["ok"]
    if value != 1:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database health check failed.",
        )
    return {"status": "ok", "database": "connected"}
