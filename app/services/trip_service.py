from typing import Any

from app.core.exceptions import InvalidTripDatesError, TripNotFoundError
from app.repositories.trip_repository import TripRepository
from app.schemas.trip import TripCreate, TripResponse, TripUpdate


class TripService:
    def __init__(self, trip_repository: TripRepository) -> None:
        self.trip_repository = trip_repository

    async def create_trip(self, owner_id: int, data: TripCreate) -> TripResponse:
        row = await self.trip_repository.create(owner_id=owner_id, **data.model_dump())
        return TripResponse.model_validate(dict(row))

    async def list_trips(self, user_id: int) -> list[TripResponse]:
        rows = await self.trip_repository.list_by_owner(user_id)
        return [TripResponse.model_validate(dict(row)) for row in rows]

    async def get_trip(self, trip_id: int, user_id: int) -> TripResponse:
        trip = await self._get_owned_trip(trip_id, user_id)
        return TripResponse.model_validate(trip)

    async def update_trip(self, trip_id: int, user_id: int, data: TripUpdate) -> TripResponse:
        current = await self._get_owned_trip(trip_id, user_id)
        merged = {**current, **data.model_dump(exclude_unset=True)}

        if merged["end_date"] < merged["start_date"]:
            raise InvalidTripDatesError()

        row = await self.trip_repository.update(
            trip_id=trip_id,
            title=merged["title"],
            destination=merged["destination"],
            description=merged["description"],
            start_date=merged["start_date"],
            end_date=merged["end_date"],
        )
        return TripResponse.model_validate(dict(row))

    async def delete_trip(self, trip_id: int, user_id: int) -> None:
        await self._get_owned_trip(trip_id, user_id)
        await self.trip_repository.delete(trip_id)

    async def _get_owned_trip(self, trip_id: int, user_id: int) -> dict[str, Any]:
        row = await self.trip_repository.get_by_id(trip_id)
        if row is None or row["owner_id"] != user_id:
            raise TripNotFoundError()
        return dict(row)