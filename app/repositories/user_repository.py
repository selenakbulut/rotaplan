import asyncpg

from app.core.exceptions import EmailAlreadyExistsError

class UserRepository:
    def __init__(self, conn: asyncpg.Connection) -> None:
        self.conn = conn

    async def get_by_id(self, user_id: int) -> asyncpg.Record | None:
        return await self.conn.fetchrow(
            """
            SELECT id, email, full_name, is_active, created_at, updated_at
            FROM users
            WHERE id = $1
            """,
            user_id,
        )

    async def get_by_email(self, email: str) -> asyncpg.Record | None:
        return await self.conn.fetchrow(
            """ 
            SELECT id, email, password_hash, full_name, is_active, created_at, updated_at
            FROM users
            WHERE lower(email) = lower($1)
            """,
            email,
        )
    async def create(
            self, email: str, password_hash: str, full_name: str
    ) -> asyncpg.Record:
        try:
            return await self.conn.fetchrow(
                """ 
                INSERT INTO users (email, password_hash, full_name)
                VALUES ($1, $2, $3)
                RETURNING id, email, full_name, is_active, created_at
                """,
                email,
                password_hash,
                full_name,
            )
        except asyncpg.UniqueViolationError as exc:
            raise EmailAlreadyExistsError() from exc