from collections.abc import AsyncIterator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app import Settings, create_app

pytestmark = pytest.mark.unit

UNREACHABLE_DATABASE_URL = "postgresql+asyncpg://u:p@127.0.0.1:1/db"


@pytest_asyncio.fixture
async def client() -> AsyncIterator[AsyncClient]:
    settings = Settings(
        database_url=UNREACHABLE_DATABASE_URL,
        cors_origins=["https://pages.example"],
        app_version="1.2.3",
    )
    app = create_app(settings)
    async with app.router.lifespan_context(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            yield client


async def test_version_does_not_touch_database(client: AsyncClient) -> None:
    response = await client.get("/version")

    assert response.status_code == 200
    assert response.json() == {"version": "1.2.3"}


async def test_health_is_503_when_database_is_down(client: AsyncClient) -> None:
    response = await client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database is unavailable"}


async def test_cors_allows_configured_origin_only(client: AsyncClient) -> None:
    allowed = await client.get("/version", headers={"Origin": "https://pages.example"})
    denied = await client.get("/version", headers={"Origin": "https://evil.example"})

    assert allowed.headers["access-control-allow-origin"] == "https://pages.example"
    assert "access-control-allow-origin" not in denied.headers
