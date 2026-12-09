import asyncio

from app.core.exceptions import EmailAlreadyExistsError
from app.core.security import hash_password
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserResponse

class AuthService:
    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    async def register(self, data: UserCreate) -> UserResponse:
        email = data.email.lower()

        if await self.user_repository.get_by_email(email) is not None:
            raise EmailAlreadyExistsError()

        password_hash = await asyncio.to_thread(hash_password, data.password)

        row = await self.user_repository.create(
            email=email,
            password_hash=password_hash,
            full_name=data.full_name,
        )
        return UserResponse.model_validate(dict(row))