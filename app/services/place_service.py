from datetime import date, timedelta
from typing import Any
from collections import defaultdict

from app.core.exceptions import PlaceNotFoundError, VisitDateOutOfRangeError, VisitTimeWithoutDateError
from app. repositories.place_repository import PlaceRepository
from app.repositories.trip_repository import TripRepository
from app.schemas.place import PlaceCreate, PlaceResponse, PlaceUpdate, ItineraryDay, ItineraryResponse
from app.services.access import get_owned_trip


class PlaceService:
    def __init__(
            self, trip_repository: TripRepository, place_repository: PlaceRepository
    ) -> None:
        self.trip_repository = trip_repository
        self.place_repository = place_repository

    async def create_place(
            self, trip_id: int, user_id: int, data: PlaceCreate
    ) -> PlaceResponse:
        trip = await get_owned_trip(self.trip_repository, trip_id, user_id)
        self._check_visit_date(trip, data.visit_date)

        row = await self.place_repository.create(trip_id=trip_id, **data.model_dump())
        return PlaceResponse.model_validate(dict(row))

    async def list_places(self, trip_id: int, user_id: int) -> list[PlaceResponse]:
        await get_owned_trip(self.trip_repository, trip_id, user_id)

        rows = await self.place_repository.list_by_trip(trip_id)
        return [PlaceResponse.model_validate(dict(row)) for row in rows]

    async def get_place(self, trip_id: int, place_id: int, user_id: int) -> PlaceResponse:
        await get_owned_trip(self.trip_repository, trip_id, user_id)

        place = await self._get_place(trip_id, place_id)
        return PlaceResponse.model_validate(place)

    async def update_place(
            self, trip_id: int, place_id: int, user_id: int, data: PlaceUpdate
    ) -> PlaceResponse:
        trip = await get_owned_trip(self.trip_repository, trip_id, user_id)
        current = await self._get_place(trip_id, place_id)
        merged = {**current, **data.model_dump(exclude_unset=True)}

        if merged['visit_time'] is not None and merged['visit_date'] is None:
            raise VisitTimeWithoutDateError()
        self._check_visit_date(trip, merged['visit_date'])

        row = await self.place_repository.update(
            place_id=place_id,
            name=merged["name"],
            address=merged["address"],
            notes=merged["notes"],
            visit_date=merged["visit_date"],
            visit_time=merged["visit_time"],
        )
        return PlaceResponse.model_validate(dict(row))

    async def delete_place(self, trip_id: int, place_id: int, user_id: int) -> None:
        await get_owned_trip(self.trip_repository, trip_id, user_id)
        await self._get_place(trip_id, place_id)

        await self.place_repository.delete(place_id)

    async def get_itinerary(self, trip_id: int, user_id: int) -> ItineraryResponse:
        trip = await get_owned_trip(self.trip_repository, trip_id, user_id)
        rows = await self.place_repository.list_by_trip(trip_id)

        places_by_date: defaultdict[date, list[PlaceResponse]] = defaultdict(list)
        unscheduled: list[PlaceResponse] = []
        for row in rows:
            place = PlaceResponse.model_validate(dict(row))
            if place.visit_date is None:
                unscheduled.append(place)
            else:
                places_by_date[place.visit_date].append(place)

        total_days = (trip["end_date"] - trip["start_date"]).days + 1
        days = []
        for offset in range(total_days):
            day = trip["start_date"] + timedelta(days=offset)
            days.append(
                ItineraryDay(
                    date=day,
                    day_number=offset + 1,
                    places=places_by_date.get(day, []),
                )
            )

        return ItineraryResponse(trip_id=trip_id, days=days, unscheduled=unscheduled)

    async def _get_place(self, trip_id: int, place_id: int) -> dict[str, Any]:
        row = await self.place_repository.get(trip_id, place_id)
        if row is None:
            raise PlaceNotFoundError()
        return dict(row)

    @staticmethod
    def _check_visit_date(trip: dict[str, Any], visit_date: date | None) -> None:
        if visit_date is None:
            return
        if not trip["start_date"] <= visit_date <= trip["end_date"]:
            raise VisitDateOutOfRangeError()
