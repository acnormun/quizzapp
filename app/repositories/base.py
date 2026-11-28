"""Shared repository helpers."""

from sqlalchemy.ext.asyncio import AsyncSession


async def commit_and_refresh(session: AsyncSession, instance) -> None:
    await session.commit()
    await session.refresh(instance)
