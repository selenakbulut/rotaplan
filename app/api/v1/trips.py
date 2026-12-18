from fastapi import APIRouter, status

from app.api.deps import CurrentUser, TripServiceDep, PlaceServiceDep
from app.schemas.trip import TripCreate, TripResponse, TripUpdate
from app.schemas.place import ItineraryResponse


router = APIRouter(prefix="/trips", tags=["trips"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_trip(
        data: TripCreate, current_user: CurrentUser, service: TripServiceDep
) -> TripResponse:
    return await service.create_trip(owner_id=current_user.id, data=data)

@router.get("")
async def list_trips(current_user: CurrentUser, service: TripServiceDep) -> list[TripResponse]:
    return await service.list_trips(user_id=current_user.id)

@router.get("/{trip_id}")
async def get_trip(
        trip_id: int, current_user: CurrentUser, service: TripServiceDep
) -> TripResponse:
    return await service.get_trip(trip_id=trip_id, user_id=current_user.id)

@router.patch("/{trip_id}")
async def update_trip(
        trip_id: int, data: TripUpdate, current_user: CurrentUser, service: TripServiceDep
) -> TripResponse:
    return await service.update_trip(trip_id=trip_id, user_id=current_user.id, data=data)

@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_trip(
        trip_id: int, current_user: CurrentUser, service: TripServiceDep
) -> None:
    await service.delete_trip(trip_id=trip_id, user_id=current_user.id)

@router.get("/{trip_id}/itinerary")
async def get_itinerary(
        trip_id: int, current_user: CurrentUser, service: PlaceServiceDep
) -> ItineraryResponse:
    return await service.get_itinerary(trip_id=trip_id, user_id=current_user.id)