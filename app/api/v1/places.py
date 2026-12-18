from fastapi import APIRouter, status

from app.api.deps import CurrentUser, PlaceServiceDep
from app.schemas.place import PlaceCreate, PlaceResponse, PlaceUpdate


router = APIRouter(prefix="/trips/{trip_id}/places", tags=["places"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_place(
        trip_id: int, data: PlaceCreate, current_user: CurrentUser, service: PlaceServiceDep
) -> PlaceResponse:
    return await service.create_place(trip_id=trip_id, user_id=current_user.id, data=data)

@router.get("")
async def list_places(
        trip_id: int, current_user: CurrentUser, service: PlaceServiceDep
) -> list[PlaceResponse]:
    return await service.list_places(trip_id=trip_id, user_id=current_user.id)

@router.get("/{place_id}")
async def get_place(
        trip_id: int, place_id: int, current_user: CurrentUser, service: PlaceServiceDep
) -> PlaceResponse:
    return await service.get_place(trip_id=trip_id, place_id=place_id, user_id=current_user.id)

@router.patch("/{place_id}")
async def update_place(
        trip_id: int, place_id: int, data: PlaceUpdate, current_user: CurrentUser, service: PlaceServiceDep
) -> PlaceResponse:
    return await service.update_place(trip_id=trip_id, place_id=place_id, user_id=current_user.id, data=data)

@router.delete("/{place_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_place(
        trip_id: int, place_id: int, current_user: CurrentUser, service: PlaceServiceDep
) -> None:
    await service.delete_place(trip_id=trip_id, place_id=place_id, user_id=current_user.id)