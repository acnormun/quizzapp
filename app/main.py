"""FastAPI application entrypoint."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  (register ORM mappers)
from app.config import settings
from app.db.base import BaseShared
from app.db.engine import shared_engine
from app.db.user_db import user_db_manager
from app.routers import progress, quizzes, users
from app.services.seed_service import seed_all


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.users_dir.mkdir(parents=True, exist_ok=True)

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


@app.get("/")
async def root():
    return {"app": "quizzapp", "status": "ok"}
