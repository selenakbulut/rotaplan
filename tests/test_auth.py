from collections.abc import Callable

from fastapi.testclient import TestClient

REGISTER_URL = "/api/v1/auth/register"
LOGIN_URL = "/api/v1/auth/login"
LOGOUT_URL = "/api/v1/auth/logout"
REFRESH_URL = "/api/v1/auth/refresh"


def test_register_returns_user_without_password(client: TestClient) -> None:
    response = client.post(
        REGISTER_URL,
        json={"email": "ayse@ornek.com", "password": "guclu-sifre-123", "full_name": "Ayşe"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "ayse@ornek.com"
    assert "password" not in body
    assert "password_hash" not in body


def test_register_duplicate_email_is_case_insensitive(client: TestClient) -> None:
    payload = {"email": "ayse@ornek.com", "password": "guclu-sifre-123", "full_name": "Ayşe"}
    client.post(REGISTER_URL, json=payload)

    response = client.post(REGISTER_URL, json={**payload, "email": "AYSE@ornek.com"})

    assert response.status_code == 409


def test_login_errors_do_not_reveal_which_field_is_wrong(client: TestClient) -> None:
    client.post(
        REGISTER_URL,
        json={"email": "ayse@ornek.com", "password": "guclu-sifre-123", "full_name": "Ayşe"},
    )

    wrong_password = client.post(
        LOGIN_URL, data={"username": "ayse@ornek.com", "password": "yanlis-sifre"}
    )
    unknown_email = client.post(
        LOGIN_URL, data={"username": "yok@ornek.com", "password": "guclu-sifre-123"}
    )

    assert wrong_password.status_code == 401
    assert unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


def test_me_requires_token(client: TestClient) -> None:
    response = client.get("/api/v1/users/me")

    assert response.status_code == 401


def test_me_returns_current_user(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> None:
    headers = auth_headers(email="mehmet@ornek.com")

    response = client.get("/api/v1/users/me", headers=headers)

    assert response.status_code == 200
    assert response.json()["email"] == "mehmet@ornek.com"


def test_refresh_token_cannot_be_reused(client: TestClient) -> None:
    client.post(
        REGISTER_URL,
        json={"email": "ayse@ornek.com", "password": "guclu-sifre-123", "full_name": "Ayşe"},
    )
    login = client.post(
        LOGIN_URL, data={"username": "ayse@ornek.com", "password": "guclu-sifre-123"}
    )
    old_refresh_token = login.json()["refresh_token"]

    first = client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh_token})
    second = client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh_token})

    assert first.status_code == 200
    assert second.status_code == 401


def test_logout_revokes_refresh_token(client) -> None:
    client.post(
        REGISTER_URL,
        json={"email": "ayse@ornek.com", "password": "guclu-sifre-123", "full_name": "Ayşe"},
    )
    login = client.post(
        LOGIN_URL, data={"username": "ayse@ornek.com", "password": "guclu-sifre-123"}
    )
    refresh_token = login.json()["refresh_token"]

    logout_response = client.post(LOGOUT_URL, json={"refresh_token": refresh_token})

    assert logout_response.status_code == 204
    refresh_response = client.post(REFRESH_URL, json={"refresh_token": refresh_token})
    assert refresh_response.status_code == 401