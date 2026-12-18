from datetime import date, time

import asyncpg


class PlaceRepository:
    def __init__(self, conn: asyncpg.Connection) -> None:
        self.conn = conn

    async def create(
        self,
        trip_id: int,
        name: str,
        address: str | None,
        notes: str | None,
        visit_date: date | None,
        visit_time: time | None,
    ) -> asyncpg.Record:
        return await self.conn.fetchrow(
            """
            INSERT INTO places (trip_id, name, address, notes, visit_date, visit_time)
            VALUES ($1, $2, $3, $4, $5, $6)
            RETURNING id, trip_id, name, address, notes, visit_date, visit_time,
                      created_at, updated_at
            """,
            trip_id,
            name,
            address,
            notes,
            visit_date,
            visit_time,
        )

    async def get(self, trip_id: int, place_id: int) -> asyncpg.Record | None:
        return await self.conn.fetchrow(
            """
            SELECT id, trip_id, name, address, notes, visit_date, visit_time,
                   created_at, updated_at
            FROM places
            WHERE id = $1 AND trip_id = $2
            """,
            place_id,
            trip_id,
        )

    async def list_by_trip(self, trip_id: int) -> list[asyncpg.Record]:
        return await self.conn.fetch(
            """
            SELECT id, trip_id, name, address, notes, visit_date, visit_time,
                   created_at, updated_at
            FROM places
            WHERE trip_id = $1
            ORDER BY visit_date NULLS LAST, visit_time NULLS LAST, id
            """,
            trip_id,
        )

    async def update(
        self,
        place_id: int,
        name: str,
        address: str | None,
        notes: str | None,
        visit_date: date | None,
        visit_time: time | None,
    ) -> asyncpg.Record:
        return await self.conn.fetchrow(
            """
            UPDATE places
            SET name = $2,
                address = $3,
                notes = $4,
                visit_date = $5,
                visit_time = $6,
                updated_at = now()
            WHERE id = $1
            RETURNING id, trip_id, name, address, notes, visit_date, visit_time,
                      created_at, updated_at
            """,
            place_id,
            name,
            address,
            notes,
            visit_date,
            visit_time,
        )

    async def delete(self, place_id: int) -> None:
        await self.conn.execute("DELETE FROM places WHERE id = $1", place_id)

    async def exists_outside_range(
        self, trip_id: int, start_date: date, end_date: date
    ) -> bool:
        return await self.conn.fetchval(
            """
            SELECT EXISTS (
                SELECT 1
                FROM places
                WHERE trip_id = $1
                  AND visit_date IS NOT NULL
                  AND (visit_date < $2 OR visit_date > $3)
            )
            """,
            trip_id,
            start_date,
            end_date,
        )