import asyncio
from datetime import datetime, timedelta, timezone

from app.core.config import settings
from app.core.exceptions import EmailAlreadyExistsError, InactiveUserError, InvalidAuthTokenError, InvalidCredentialsError
from app.core.security import create_access_token, decode_access_token, generate_refresh_token, hash_password, hash_refresh_token, verify_password
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenResponse
from app.schemas.user import UserCreate, UserResponse

class AuthService:
    def __init__(
            self,
            user_repository: UserRepository,
            refresh_token_repository: RefreshTokenRepository,
    ) -> None:
        self.user_repository = user_repository
        self.refresh_token_repository = refresh_token_repository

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

        return await self._issue_tokens(row["id"])

    async def get_user_from_token(self, token: str) -> UserResponse:
        user_id = decode_access_token(token)

        row = await self.user_repository.get_by_id(user_id)
        if row is None:
            raise InvalidAuthTokenError()
        if not row["is_active"]:
            raise InactiveUserError()

        return UserResponse.model_validate(dict(row))

    async def refresh(self, refresh_token: str) -> TokenResponse:
        new_refresh_token = generate_refresh_token()

        user_id = await self.refresh_token_repository.rotate(
            old_hash=hash_refresh_token(refresh_token),
            new_hash=hash_refresh_token(new_refresh_token),
            expires_at=self._refresh_token_expires_at(),
        )
        if user_id is None:
            raise InvalidAuthTokenError()

        user = await self.user_repository.get_by_id(user_id)
        if user is None or not user["is_active"]:
            raise InactiveUserError()

        return TokenResponse(
            access_token=create_access_token(user_id),
            refresh_token=new_refresh_token,
        )

    async def logout(self, refresh_token: str) -> None:
        await self.refresh_token_repository.revoke(hash_refresh_token(refresh_token))

    async def _issue_tokens(self, user_id: int) -> TokenResponse:
        refresh_token = generate_refresh_token()
        await self.refresh_token_repository.create(
            user_id=user_id,
            token_hash=hash_refresh_token(refresh_token),
            expires_at=self._refresh_token_expires_at(),
        )
        return TokenResponse(
            access_token=create_access_token(user_id),
            refresh_token=refresh_token,
        )

    @staticmethod
    def _refresh_token_expires_at() -> datetime:
        return datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)