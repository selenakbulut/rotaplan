from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.api.deps import AuthServiceDep
from app.schemas.auth import TokenResponse
from app.schemas.user import UserCreate,UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
        data: UserCreate,
        service: AuthServiceDep) -> UserResponse:
    return await service.register(data)

@router.post("/login")
async def login(
        form: Annotated[OAuth2PasswordRequestForm, Depends()],
        service: AuthServiceDep,
) -> TokenResponse:
    return await service.login(email=form.username, password=form.password)
