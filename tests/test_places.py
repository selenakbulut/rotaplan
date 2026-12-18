from collections.abc import Callable
from typing import Any
from urllib import response

from fastapi.testclient import TestClient

from tests.helpers import create_trip


def places_url(trip_id: int) -> str:
    return f"/api/v1/trips/{trip_id}/places"


def create_place(
        client: TestClient, headers: dict[str, str], trip_id: int, **overrides: Any
) -> dict[str, Any]:
    payload = {"name": "Kolezyum", "visit_date": "2027-03-13", **overrides}
    response = client.post(places_url(trip_id), json=payload, headers=headers)

    assert response.status_code == 201
    return response.json()


def test_create_place_returns_place_linked_to_trip(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()
    trip = create_trip(client, headers)

    place = create_place(client, headers, trip["id"], visit_time="10:00:00")

    assert place["trip_id"] == trip["id"]
    assert place["name"] == "Kolezyum"
    assert place["visit_time"] == "10:00:00"


def test_create_place_rejects_date_outside_trip(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()
    trip = create_trip(client, headers)

    response = client.post(
        places_url(trip["id"]),
        json={"name": "Kolezyum", "visit_date": "2027-04-01"},
        headers=headers,
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Ziyaret tarihi gezinin tarih aralığında olmalıdır."


def test_create_place_rejects_time_without_date(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()
    trip = create_trip(client, headers)

    response = client.post(
        places_url(trip["id"]),
        json={"name": "Kolezyum", "visit_time": "10:00:00"},
        headers=headers,
    )

    assert response.status_code == 422


def test_place_is_not_accessible_through_another_trip(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()
    rome = create_trip(client, headers, title="Roma")
    paris = create_trip(client, headers, title="Paris", destination="Paris")
    place = create_place(client, headers, rome["id"])

    response = client.get(f"{places_url(paris['id'])}/{place['id']}", headers=headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Mekan bulunamadı."


def test_other_user_cannot_access_places(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    owner = auth_headers(email="ayse@ornek.com")
    stranger = auth_headers(email="mehmet@ornek.com")
    trip = create_trip(client, owner)
    create_place(client, owner, trip["id"])

    response = client.get(places_url(trip["id"]), headers=stranger)

    assert response.status_code == 404
    assert response.json()["detail"] == "Gezi bulunamadı."


def test_update_rejects_clearing_date_when_time_is_set(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()
    trip = create_trip(client, headers)
    place = create_place(client, headers, trip["id"], visit_time="10:00:00")

    response = client.patch(
        f"{places_url(trip['id'])}/{place['id']}",
        json={"visit_date": None},
        headers=headers,
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Ziyaret saati için ziyaret tarihi de girilmelidir."


def test_itinerary_includes_every_day_and_unscheduled_places(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()
    trip = create_trip(client, headers)
    create_place(client, headers, trip["id"], name="Kolezyum", visit_date="2027-03-13")
    create_place(client, headers, trip["id"], name="Trastevere", visit_date=None)

    response = client.get(f"/api/v1/trips/{trip['id']}/itinerary", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert len(body["days"]) == 5
    assert body["days"][0]["date"] == "2027-03-12"
    assert body["days"][0]["places"] == []
    assert [p["name"] for p in body["days"][1]["places"]] == ["Kolezyum"]
    assert body["days"][-1]["date"] == "2027-03-16"
    assert [p["name"] for p in body["unscheduled"]] == ["Trastevere"]


def test_trip_dates_cannot_exclude_existing_places(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()
    trip = create_trip(client, headers)
    create_place(client, headers, trip["id"], visit_date="2027-03-15")

    response = client.patch(
        f"/api/v1/trips/{trip['id']}", json={"end_date": "2027-03-14"}, headers=headers
    )

    assert response.status_code == 409
    unchanged = client.get(f"/api/v1/trips/{trip['id']}", headers=headers).json()
    assert unchanged["end_date"] == "2027-03-16"


def test_trip_dates_can_change_when_places_stay_inside(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()
    trip = create_trip(client, headers)
    create_place(client, headers, trip["id"], visit_date="2027-03-13")

    response = client.patch(
        f"/api/v1/trips/{trip['id']}", json={"end_date": "2027-03-14"}, headers=headers
    )

    assert response.status_code == 200
    assert response.json()["end_date"] == "2027-03-14"


def test_list_places_orders_by_date_then_time(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()
    trip = create_trip(client, headers)
    create_place(client, headers, trip["id"], name="Tarihsiz", visit_date=None)
    create_place(client, headers, trip["id"], name="14 Mart 09:00",
                 visit_date="2027-03-14", visit_time="09:00:00")
    create_place(client, headers, trip["id"], name="13 Mart 18:00",
                 visit_date="2027-03-13", visit_time="18:00:00")
    create_place(client, headers, trip["id"], name="13 Mart 10:00",
                 visit_date="2027-03-13", visit_time="10:00:00")

    response = client.get(places_url(trip["id"]), headers=headers)

    names = [place["name"] for place in response.json()]
    assert names == ["13 Mart 10:00", "13 Mart 18:00", "14 Mart 09:00", "Tarihsiz"]