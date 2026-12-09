from typing import Annotated
import asyncpg
from fastapi import APIRouter, Depends

from app.db.database import get_connection

router = APIRouter(tags=["health"])

@router.get("/health")
async def health_check(
    conn: Annotated[asyncpg.Connection, Depends(get_connection)],
) -> dict[str, str]:
    result = await conn.fetchval("SELECT 1")
    return {
        "status": "ok",
        "database": "ok" if result == 1 else "error",
    }