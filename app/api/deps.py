from typing import Annotated

import asyncpg
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from app.db.database import get_connection
from app.repositories.user_repository import UserRepository
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.trip_repository import TripRepository
from app.repositories.place_repository import PlaceRepository
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService
from app.services.trip_service import TripService
from app.services.place_service import PlaceService


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

DbConnection = Annotated[asyncpg.Connection, Depends(get_connection)] #alias

async def get_auth_service(conn: DbConnection) -> AuthService:
    return AuthService(
        user_repository=UserRepository(conn),
        refresh_token_repository=RefreshTokenRepository(conn),
    )

AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]

async def get_current_user(
        token: Annotated[str, Depends(oauth2_scheme)],
        service: AuthServiceDep,
) -> UserResponse:
    return await service.get_user_from_token(token)

CurrentUser = Annotated[UserResponse, Depends(get_current_user)]

async def get_trip_service(conn: DbConnection) -> TripService:
    return TripService(
        trip_repository=TripRepository(conn),
        place_repository=PlaceRepository(conn),
    )

TripServiceDep = Annotated[TripService, Depends(get_trip_service)]

async def get_place_service(conn: DbConnection) -> PlaceService:
    return PlaceService(
        trip_repository=TripRepository(conn),
        place_repository=PlaceRepository(conn),
    )

PlaceServiceDep = Annotated[PlaceService, Depends(get_place_service)]