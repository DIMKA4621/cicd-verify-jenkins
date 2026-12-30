import pytest
from sqlalchemy import text

from app.database import Database
from app.seed import seed_songs
from app.seed_data import PLAYLISTS, SONGS

pytestmark = pytest.mark.integration


async def _count(database: Database, table: str) -> int:
    async with database.engine.connect() as connection:
        return (await connection.execute(text(f"SELECT count(*) FROM {table}"))).scalar_one()


async def test_seed_fills_empty_database(database: Database) -> None:
    assert await seed_songs(database) == 50

    assert await _count(database, "song") == 50
    assert await _count(database, "artist") == len({artist for _, artist, _ in SONGS})
    assert await _count(database, "playlist") == 3
    assert await _count(database, "playlist_song") == sum(len(names) for *_, names in PLAYLISTS)


async def test_seed_playlists_contain_declared_songs(database: Database) -> None:
    await seed_songs(database)

    async with database.engine.connect() as connection:
        rows = await connection.execute(
            text(
                "SELECT p.name, s.name FROM playlist_song ps "
                "JOIN playlist p ON p.id = ps.playlist_id JOIN song s ON s.id = ps.song_id"
            )
        )
        stored = {(playlist, song) for playlist, song in rows}

    assert stored == {(name, song) for name, _, songs in PLAYLISTS for song in songs}


async def test_seed_twice_keeps_counts(database: Database) -> None:
    await seed_songs(database)

    assert await seed_songs(database) == 0
    assert await _count(database, "song") == 50
    assert await _count(database, "playlist") == 3


async def test_seed_skips_non_empty_database(database: Database) -> None:
    async with database.engine.begin() as connection:
        await connection.execute(text("INSERT INTO artist (name) VALUES ('Me')"))
        await connection.execute(
            text("INSERT INTO song (name, artist_id) SELECT 'Own', id FROM artist")
        )

    assert await seed_songs(database) == 0
    assert await _count(database, "song") == 1
    assert await _count(database, "playlist") == 0
