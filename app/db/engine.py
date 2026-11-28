"""Shared database engine and session factory."""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.config import settings

# NullPool avoids reusing aiosqlite connections across event loops (important
# under TestClient / uvicorn workers that each run their own loop).
shared_engine = create_async_engine(
    settings.shared_db_url, echo=False, poolclass=NullPool, connect_args={"timeout": 10}
)

SharedSession = async_sessionmaker(shared_engine, expire_on_commit=False, class_=AsyncSession)
