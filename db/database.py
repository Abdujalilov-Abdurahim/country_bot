import asyncpg
import logging
from config import config

logger = logging.getLogger(__name__)


class Database:
    """PostgreSQL ulanishini boshqaruvchi klass."""

    def __init__(self) -> None:
        self._pool: asyncpg.Pool | None = None

    async def connect(self) -> None:
        """Ulanish pool yaratish."""
        self._pool = await asyncpg.create_pool(
            dsn=config.DATABASE_URL,
            min_size=2,
            max_size=10,
        )
        logger.info("PostgreSQL ga ulandi ✅")

    async def disconnect(self) -> None:
        """Ulanishni yopish."""
        if self._pool:
            await self._pool.close()
            logger.info("PostgreSQL ulanishi yopildi.")

    @property
    def pool(self) -> asyncpg.Pool:
        if self._pool is None:
            raise RuntimeError("Ma'lumotlar bazasiga ulanilmagan!")
        return self._pool

    async def execute(self, query: str, *args) -> str:
        async with self.pool.acquire() as conn:
            return await conn.execute(query, *args)

    async def fetchrow(self, query: str, *args) -> asyncpg.Record | None:
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(query, *args)

    async def fetch(self, query: str, *args) -> list[asyncpg.Record]:
        async with self.pool.acquire() as conn:
            return await conn.fetch(query, *args)

    async def fetchval(self, query: str, *args):
        async with self.pool.acquire() as conn:
            return await conn.fetchval(query, *args)


# Global obyekt — barcha joyda shu ishlatiladi
db = Database()