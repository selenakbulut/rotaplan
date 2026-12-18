from typing import Any

from app.core.exceptions import TripNotFoundError
from app.repositories.trip_repository import TripRepository


async def get_owned_trip(
        trip_repository: TripRepository, trip_id: int, user_id: int
) -> dict[str, Any]:
    row = await trip_repository.get_by_id(trip_id)
    if row is None or row["owner_id"] != user_id:
        raise TripNotFoundError()
    return dict(row)