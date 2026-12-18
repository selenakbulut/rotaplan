from typing import Any

from fastapi.testclient import TestClient


TRIPS_URL = "/api/v1/trips"

VALID_TRIP = {
    "title": "Bahar tatili",
    "destination": "Roma",
    "description": "Arkadaşlarla 5 gün",
    "start_date": "2027-03-12",
    "end_date": "2027-03-16",
}


def create_trip(
        client: TestClient, headers: dict[str, str], **overrides: Any
) -> dict[str, Any]:
    response = client.post(TRIPS_URL, json={**VALID_TRIP, **overrides}, headers=headers)

    assert response.status_code == 201
    return response.json()