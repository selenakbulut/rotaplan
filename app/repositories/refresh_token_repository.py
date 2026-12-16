from datetime import datetime

import asyncpg

class RefreshTokenRepository:
    def __init__(self, conn: asyncpg.Connection) -> None:
        self.conn = conn

    async def create(self, user_id: int, token_hash: str, expires_at: datetime) -> None:
        await self.conn.execute(
            """
            INSERT INTO refresh_tokens (user_id, token_hash, expires_at)
            VALUES ($1, $2, $3)
            """,
            user_id,
            token_hash,
            expires_at,
        )

    async def rotate(self, old_hash: str, new_hash: str, expires_at: datetime) -> int | None:
        async with self.conn.transaction():
            user_id = await self.conn.fetchval(
                """
                UPDATE refresh_tokens
                SET revoked_at = now()
                WHERE token_hash = $1
                    AND revoked_at IS NULL
                    AND expires_at > now()
                RETURNING user_id
                """,
                old_hash,
            )
            if user_id is None:
                return None

            await self.create(user_id, new_hash, expires_at)
            return user_id

    async def revoke(self, token_hash: str) -> None:
        await self.conn.execute(
            """
            UPDATE refresh_tokens
            SET revoked_at = now()
            WHERE token_hash = $1 AND revoked_at IS NULL
            """,
            token_hash,
        )