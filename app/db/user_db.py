"""Per-user database management.

One SQLite file per user (``data/users/<id>.db``) holds that user's attempts
and answers. Engines are created lazily on first access and cached with an LRU
+ idle-TTL eviction policy so we never hold thousands of connections open.
"""

import time
from collections import OrderedDict

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlalchemy.pool import NullPool

from app.config import settings
from app.db.base import BaseUser


class UserDBManager:
    def __init__(self) -> None:
        self._engines: "OrderedDict[int, tuple[AsyncEngine, float]]" = OrderedDict()

    async def _build_engine(self, user_id: int) -> AsyncEngine:
        settings.users_dir.mkdir(parents=True, exist_ok=True)
        engine = create_async_engine(settings.user_db_url(user_id), echo=False, poolclass=NullPool)
        async with engine.begin() as conn:
            await conn.run_sync(BaseUser.metadata.create_all)
        return engine

    async def get_engine(self, user_id: int) -> AsyncEngine:
        if user_id in self._engines:
            engine, _ = self._engines.pop(user_id)
            self._engines[user_id] = (engine, time.monotonic())
            return engine

        engine = await self._build_engine(user_id)
        self._engines[user_id] = (engine, time.monotonic())
        await self._prune()
        return engine

    async def _prune(self) -> None:
        now = time.monotonic()
        for uid in list(self._engines.keys()):
            engine, last = self._engines[uid]
            if now - last > settings.engine_idle_ttl_seconds:
                self._engines.pop(uid, None)
                await engine.dispose()

        while len(self._engines) > settings.engine_cache_size:
            uid, (engine, _) = self._engines.popitem(last=False)
            await engine.dispose()

    async def dispose_all(self) -> None:
        for uid in list(self._engines.keys()):
            engine, _ = self._engines.pop(uid)
            await engine.dispose()


user_db_manager = UserDBManager()
