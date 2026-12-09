from typing import Annotated

import asyncpg
from fastapi import Depends

from app.db.database import get_connection
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService

DbConnection = Annotated[asyncpg.Connection, Depends(get_connection)] #alias

async def get_auth_service(conn: DbConnection) -> AuthService:
    return AuthService(UserRepository(conn))