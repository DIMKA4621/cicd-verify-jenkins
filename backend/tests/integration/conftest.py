import os
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.engine import make_url

from app import Settings, create_app
from app.database import Database

ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"
TRUNCATE_ALL = "TRUNCATE playlist_song, playlist, song, artist RESTART IDENTITY CASCADE"


@pytest.fixture(scope="session")
def test_database_url() -> str:
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.fail(
            "TEST_DATABASE_URL is not set. Point it at an empty PostgreSQL database whose name "
            "ends with _test, e.g. postgresql+asyncpg://app:app@localhost:5432/app_test",
            pytrace=False,
        )
    database = make_url(url).database or ""
    if not database.endswith("_test"):
        pytest.fail(
            f"TEST_DATABASE_URL points at '{database}': the database name must end with _test "
            "because every test run truncates its tables",
            pytrace=False,
        )
    return url


@pytest.fixture(scope="session")
def alembic_cfg(test_database_url: str) -> Config:
    config = Config(str(ALEMBIC_INI))
    config.set_main_option("sqlalchemy.url", test_database_url.replace("%", "%%"))
    return config


@pytest.fixture(scope="session", autouse=True)
def migrated_database(alembic_cfg: Config) -> None:
    command.upgrade(alembic_cfg, "head")


@pytest_asyncio.fixture
async def database(test_database_url: str) -> AsyncIterator[Database]:
    database = Database(test_database_url)
    async with database.engine.begin() as connection:
        await connection.execute(text(TRUNCATE_ALL))
    yield database
    await database.dispose()


@pytest_asyncio.fixture
async def client(test_database_url: str) -> AsyncIterator[AsyncClient]:
    app = create_app(Settings(database_url=test_database_url, cors_origins=[], app_version="test"))
    async with app.state.database.engine.begin() as connection:
        await connection.execute(text(TRUNCATE_ALL))
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client
    await app.state.database.dispose()
