"""FastAPI application entrypoint."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from sqlalchemy import text

from app import models  # noqa: F401  (register ORM mappers)
from app.config import settings
from app.db.base import BaseShared
from app.db.engine import shared_engine
from app.db.user_db import user_db_manager
from app.routers import emails, progress, quizzes, users
from app.services.seed_service import seed_all


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.users_dir.mkdir(parents=True, exist_ok=True)

    # WAL + busy timeout let background writers (the email outbox) run
    # concurrently with in-flight read transactions without "database is locked".
    async with shared_engine.connect() as conn:
        await conn.execute(text("PRAGMA journal_mode=WAL"))
        await conn.execute(text("PRAGMA busy_timeout=5000"))
        await conn.execute(text("PRAGMA foreign_keys=ON"))

    async with shared_engine.begin() as conn:
        await conn.run_sync(BaseShared.metadata.create_all)

    await seed_all()

    yield

    await user_db_manager.dispose_all()
    await shared_engine.dispose()


app = FastAPI(title="quizzapp", version="0.1.0", lifespan=lifespan)

app.include_router(users.router)
app.include_router(quizzes.router)
app.include_router(progress.router)
app.include_router(emails.router)

STATIC_DIR = Path(__file__).resolve().parent / "static"


@app.get("/", include_in_schema=False)
async def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health():
    return {"app": "quizzapp", "status": "ok"}
