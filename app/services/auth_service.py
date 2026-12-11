import asyncio

from app.core.exceptions import EmailAlreadyExistsError, InactiveUserError, InvalidAuthTokenError, InvalidCredentialsError
from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenResponse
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

    async def login(self,email: str, password: str) -> TokenResponse:
        row = await self.user_repository.get_by_email(email)
        if row is None:
            raise InvalidCredentialsError()

        is_valid = await asyncio.to_thread(verify_password, password, row["password_hash"])
        if not is_valid:
            raise InvalidCredentialsError()

        if not row["is_active"]:
            raise InactiveUserError()

        return TokenResponse(access_token=create_access_token(row["id"]))

    async def get_user_from_token(self, token: str) -> UserResponse:
        user_id = decode_access_token(token)

        row = await self.user_repository.get_by_id(user_id)
        if row is None:
            raise InvalidAuthTokenError()
        if not row["is_active"]:
            raise InactiveUserError()

        return UserResponse.model_validate(dict(row))