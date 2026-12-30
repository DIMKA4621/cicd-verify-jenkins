import asyncio

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

pytestmark = pytest.mark.integration


def _run(database_url: str, sql: str) -> list[tuple]:
    async def execute() -> list[tuple]:
        engine = create_async_engine(database_url)
        try:
            async with engine.begin() as connection:
                result = await connection.execute(text(sql))
                return [tuple(row) for row in result] if result.returns_rows else []
        finally:
            await engine.dispose()

    return asyncio.run(execute())


@pytest.fixture
def config(alembic_cfg: Config):
    yield alembic_cfg
    command.upgrade(alembic_cfg, "head")


def test_models_match_migrations(config: Config) -> None:
    command.upgrade(config, "head")

    command.check(config)


def test_normalization_keeps_data_and_downgrade_restores_it(
    config: Config, test_database_url: str
) -> None:
    command.downgrade(config, "base")
    command.upgrade(config, "1")
    _run(
        test_database_url,
        "INSERT INTO song (name, artist) VALUES "
        "('Yesterday', 'The Beatles'), ('Help!', 'The Beatles'), ('Jolene', 'Dolly Parton')",
    )

    command.upgrade(config, "2")

    assert _run(test_database_url, "SELECT name FROM artist ORDER BY name") == [
        ("Dolly Parton",),
        ("The Beatles",),
    ]
    assert _run(
        test_database_url,
        "SELECT s.name, a.name, s.description FROM song s JOIN artist a ON a.id = s.artist_id "
        "ORDER BY s.id",
    ) == [
        ("Yesterday", "The Beatles", None),
        ("Help!", "The Beatles", None),
        ("Jolene", "Dolly Parton", None),
    ]

    command.upgrade(config, "head")
    assert _run(test_database_url, "SELECT count(*) FROM playlist") == [(0,)]

    command.downgrade(config, "1")
    assert _run(test_database_url, "SELECT name, artist FROM song ORDER BY id") == [
        ("Yesterday", "The Beatles"),
        ("Help!", "The Beatles"),
        ("Jolene", "Dolly Parton"),
    ]
