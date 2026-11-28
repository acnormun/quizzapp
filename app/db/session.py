"""FastAPI dependency providing a shared-database session."""

from typing import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.engine import SharedSession


async def get_session() -> AsyncIterator[AsyncSession]:
    async with SharedSession() as session:
        yield session
