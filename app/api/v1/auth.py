from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import get_auth_service
from app.schemas.user import UserCreate,UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
        data: UserCreate,
        service: Annotated[AuthService, Depends(get_auth_service)],
) -> UserResponse:
    return await service.register(data)
