from datetime import date

import asyncpg


class TripRepository:
    def __init__(self, conn:asyncpg.Connection) -> None:
        self.conn = conn

    async def create(
            self,
            owner_id: int,
            title: str,
            destination: str,
            description: str | None,
            start_date: date,
            end_date: date,
    ) -> asyncpg.Record:
        return await self.conn.fetchrow(
            """
            INSERT INTO trips (owner_id, title, destination, description, start_date, end_date)
            VALUES ($1, $2, $3, $4, $5, $6)
            RETURNING id, owner_id, title, destination, description, start_date, end_date, created_at, updated_at
            """,
            owner_id,
            title,
            destination,
            description,
            start_date,
            end_date,
        )

    async def get_by_id(self, trip_id: int) -> asyncpg.Record | None:
        return await self.conn.fetchrow(
            """
            SELECT id, owner_id, title, destination, description, start_date, end_date, created_at, updated_at
            FROM trips
            WHERE id = $1
            """,
            trip_id,
        )

    async def list_by_owner(self, owner_id: int) -> list[asyncpg.Record]:
        return await self.conn.fetch(
            """
            SELECT id, owner_id, title, destination, description, start_date, end_date, created_at, updated_at
            FROM trips
            WHERE owner_id = $1
            ORDER BY start_date, id
            """,
            owner_id,
        )

    async def update(
            self,
            trip_id: int,
            title: str,
            destination: str,
            description: str | None,
            start_date: date,
            end_date: date,
    ) -> asyncpg.Record:
        return await self.conn.fetchrow(
            """
            UPDATE trips
            SET title = $2, 
                destination = $3,
                description = $4, 
                start_date = $5, 
                end_date = $6,
                updated_at = now()
            WHERE id = $1
            RETURNING id, owner_id, title, destination, description, start_date, end_date, created_at, updated_at
            """,
            trip_id,
            title,
            destination,
            description,
            start_date,
            end_date,
        )

    async def delete(self, trip_id: int) -> None:
        await self.conn.execute("DELETE FROM trips WHERE id = $1", trip_id)