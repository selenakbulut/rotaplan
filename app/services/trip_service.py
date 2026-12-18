from typing import Any

from app.core.exceptions import InvalidTripDatesError, TripDatesConflictError
from app.repositories.trip_repository import TripRepository
from app.repositories.place_repository import PlaceRepository
from app.schemas.trip import TripCreate, TripResponse, TripUpdate
from app.services.access import get_owned_trip


class TripService:
    def __init__(self, trip_repository: TripRepository, place_repository: PlaceRepository) -> None:
        self.trip_repository = trip_repository
        self.place_repository = place_repository

    async def create_trip(self, owner_id: int, data: TripCreate) -> TripResponse:
        row = await self.trip_repository.create(owner_id=owner_id, **data.model_dump())
        return TripResponse.model_validate(dict(row))

    async def list_trips(self, user_id: int) -> list[TripResponse]:
        rows = await self.trip_repository.list_by_owner(user_id)
        return [TripResponse.model_validate(dict(row)) for row in rows]

    async def get_trip(self, trip_id: int, user_id: int) -> TripResponse:
        trip = await get_owned_trip(self.trip_repository, trip_id, user_id)
        return TripResponse.model_validate(trip)

    async def update_trip(self, trip_id: int, user_id: int, data: TripUpdate) -> TripResponse:
        current = await get_owned_trip(self.trip_repository, trip_id, user_id)
        merged = {**current, **data.model_dump(exclude_unset=True)}

        if merged["end_date"] < merged["start_date"]:
            raise InvalidTripDatesError()

        dates_changed = (
                merged["start_date"] != current["start_date"]
                or merged["end_date"] != current["end_date"]
        )
        if dates_changed and await self.place_repository.exists_outside_range(
                trip_id, merged["start_date"], merged["end_date"]
        ):
            raise TripDatesConflictError()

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
        await get_owned_trip(self.trip_repository, trip_id, user_id)
        await self.trip_repository.delete(trip_id)