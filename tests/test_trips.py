from collections.abc import Callable

from fastapi.testclient import TestClient

TRIPS_URL = "/api/v1/trips"

VALID_TRIP = {
    "title": "Bahar tatili",
    "destination": "Roma",
    "description": "Arkadaşlarla 5 gün",
    "start_date": "2027-03-12",
    "end_date": "2027-03-16",
}


def create_trip(client: TestClient, headers: dict[str, str], **overrides: str) -> dict:
    response = client.post(TRIPS_URL, json={**VALID_TRIP, **overrides}, headers=headers)
    assert response.status_code == 201
    return response.json()


def test_create_trip_sets_owner_from_token(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()
    me = client.get("/api/v1/users/me", headers=headers).json()

    trip = create_trip(client, headers)

    assert trip["owner_id"] == me["id"]
    assert trip["title"] == "Bahar tatili"


def test_create_trip_rejects_end_before_start(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()

    response = client.post(
        TRIPS_URL, json={**VALID_TRIP, "end_date": "2027-03-01"}, headers=headers
    )

    assert response.status_code == 422


def test_other_user_cannot_access_trip(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    owner = auth_headers(email="ayse@ornek.com")
    stranger = auth_headers(email="mehmet@ornek.com")
    trip = create_trip(client, owner)
    trip_url = f"{TRIPS_URL}/{trip['id']}"

    get_response = client.get(trip_url, headers=stranger)
    patch_response = client.patch(trip_url, json={"title": "Ele geçirildi"}, headers=stranger)
    delete_response = client.delete(trip_url, headers=stranger)

    assert get_response.status_code == 404
    assert patch_response.status_code == 404
    assert delete_response.status_code == 404
    assert client.get(trip_url, headers=owner).json()["title"] == "Bahar tatili"


def test_patch_updates_only_sent_fields(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()
    trip = create_trip(client, headers)

    response = client.patch(
        f"{TRIPS_URL}/{trip['id']}", json={"end_date": "2027-03-18"}, headers=headers
    )

    assert response.status_code == 200
    body = response.json()
    assert body["end_date"] == "2027-03-18"
    assert body["title"] == trip["title"]
    assert body["start_date"] == trip["start_date"]


def test_patch_rejects_end_before_existing_start(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()
    trip = create_trip(client, headers)

    response = client.patch(
        f"{TRIPS_URL}/{trip['id']}", json={"end_date": "2027-03-01"}, headers=headers
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Bitiş tarihi başlangıç tarihinden önce olamaz."


def test_patch_rejects_null_title(
        client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()
    trip = create_trip(client, headers)

    response = client.patch(f"{TRIPS_URL}/{trip['id']}", json={"title": None}, headers=headers)

    assert response.status_code == 422
    unchanged = client.get(f"{TRIPS_URL}/{trip['id']}", headers=headers).json()
    assert unchanged["title"] == trip["title"]


def test_patch_can_clear_description(
        client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()
    trip = create_trip(client, headers)

    response = client.patch(f"{TRIPS_URL}/{trip['id']}", json={"description": None}, headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["description"] is None


def test_list_trips_returns_only_own_trips(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    ayse = auth_headers(email="ayse@ornek.com")
    mehmet = auth_headers(email="mehmet@ornek.com")
    create_trip(client, ayse, title="Ayşe'nin gezisi")
    create_trip(client, mehmet, title="Mehmet'in gezisi")

    response = client.get(TRIPS_URL, headers=ayse)

    assert response.status_code == 200
    titles = [trip["title"] for trip in response.json()]
    assert titles == ["Ayşe'nin gezisi"]


def test_delete_trip(
        client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()
    trip = create_trip(client, headers)
    trip_url = f"{TRIPS_URL}/{trip['id']}"

    delete_response = client.delete(trip_url, headers=headers)

    assert delete_response.status_code == 204
    get_response = client.get(trip_url, headers=headers)
    assert get_response.status_code == 404
    assert get_response.json()["detail"] == "Gezi bulunamadı."


def test_get_unknown_trip_returns_404(
        client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers()

    response = client.get(f"{TRIPS_URL}/999999", headers=headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Gezi bulunamadı."