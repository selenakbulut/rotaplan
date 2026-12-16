import asyncio
import os
from collections.abc import Callable, Iterator

os.environ["DB_NAME"] = "rotaplan_test"

import asyncpg  # noqa: E402
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.config import settings  # noqa: E402
from app.db.migrate import run_migrations  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def prepare_database() -> None:
    assert settings.db_name == "rotaplan_test", "Testler gerçek veritabanında çalıştırılamaz!"
    asyncio.run(run_migrations())


async def _truncate_tables() -> None:
    conn = await asyncpg.connect(**settings.db_connection_kwargs)
    try:
        await conn.execute("TRUNCATE users RESTART IDENTITY CASCADE")
    finally:
        await conn.close()


@pytest.fixture(autouse=True)
def clean_database() -> None:
    asyncio.run(_truncate_tables())


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_headers(client: TestClient) -> Callable[..., dict[str, str]]:
    def _auth_headers(
        email: str = "ayse@ornek.com", password: str = "guclu-sifre-123"
    ) -> dict[str, str]:
        client.post(
            "/api/v1/auth/register",
            json={"email": email, "password": password, "full_name": "Test Kullanıcı"},
        )
        response = client.post(
            "/api/v1/auth/login", data={"username": email, "password": password}
        )
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return _auth_headers