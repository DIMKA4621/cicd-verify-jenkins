import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.integration


async def test_artists_are_empty_at_start(client: AsyncClient) -> None:
    assert (await client.get("/artists")).json() == []


async def test_artists_with_song_counts_sorted_by_name(client: AsyncClient) -> None:
    for name, artist in [("a", "zed"), ("b", "Alpha"), ("c", "zed")]:
        await client.post("/songs", json={"name": name, "artist": artist})

    artists = (await client.get("/artists")).json()

    assert [(a["name"], a["songs_count"]) for a in artists] == [("Alpha", 1), ("zed", 2)]
    assert all(isinstance(a["id"], int) for a in artists)
