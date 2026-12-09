import asyncio
from pathlib import Path

import asyncpg

from app.core.config import settings

MIGRATIONS_DIR = Path(__file__).resolve().parents[2] / "migrations"

async def ensure_migrations_table(conn: asyncpg.Connection) -> None:
    await conn.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version    TEXT PRIMARY KEY,
            applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )

async def get_applied_versions(conn: asyncpg.Connection) -> set[str]:
    rows = await conn.fetch("SELECT version FROM schema_migrations")
    return {row["version"] for row in rows}


async def run_migrations() -> None:
    conn = await asyncpg.connect(**settings.db_connection_kwargs)
    try:
        await ensure_migrations_table(conn)
        applied = await get_applied_versions(conn)

        files = sorted(MIGRATIONS_DIR.glob("*.sql"))
        pending = [f for f in files if f.stem not in applied]

        if not pending:
            print("Uygulanacak migration yok, veritabanı güncel.")
            return

        for path in pending:
            sql = path.read_text(encoding="utf-8")
            async with conn.transaction():
                await conn.execute(sql)
                await conn.execute(
                    "INSERT INTO schema_migrations (version) VALUES ($1)",
                    path.stem,
                )
            print(f"Uygulandı: {path.name}")
    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(run_migrations())