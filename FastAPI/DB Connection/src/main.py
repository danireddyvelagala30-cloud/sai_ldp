from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.db.init_db import init_db
from src.routes import health, tasks, users


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(
    title="FastAPI DB Connection & CRUD Practice",
    description="Clean src-layout FastAPI + SQLite project for DB connection and CRUD practice.",
    version="2.0.0",
    lifespan=lifespan,
)

app.include_router(health.router)
app.include_router(users.router)
app.include_router(tasks.router)
