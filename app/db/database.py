from collections.abc import AsyncIterator
import asyncpg

from app.core.config import settings

class Database:
    def __init__(self) -> None:
        self.pool: asyncpg.Pool | None = None

    async def connect(self) -> None:
        self.pool = await asyncpg.create_pool(
            host=settings.db_host,
            port=settings.db_port,
            user=settings.db_user,
            password=settings.db_password,
            database=settings.db_name,
            min_size=1,
            max_size=10,
        )

    async def disconnect(self) -> None:
        if self.pool is not None:
            await self.pool.close()

db = Database()

async def get_connection() -> AsyncIterator[asyncpg.Connection]:
    if db.pool is None:
        raise RuntimeError("Veritabanı havuzu başlatılmadı.")
    async with db.pool.acquire() as connection:
        yield connection