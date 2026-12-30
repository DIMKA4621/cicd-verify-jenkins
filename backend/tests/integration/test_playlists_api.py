import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.integration


async def _song(client: AsyncClient, name: str) -> dict:
    response = await client.post("/songs", json={"name": name, "artist": "Band"})
    assert response.status_code == 201
    return response.json()


async def _playlist(client: AsyncClient, name: str = "Mix", **extra: str) -> dict:
    response = await client.post("/playlists", json={"name": name, **extra})
    assert response.status_code == 201
    return response.json()


async def test_crud_full_cycle(client: AsyncClient) -> None:
    created = await _playlist(client, description="Songs for a drive.")
    assert created == {
        "id": 1,
        "name": "Mix",
        "description": "Songs for a drive.",
        "songs_count": 0,
    }

    assert (await client.get("/playlists")).json() == [created]
    assert (await client.get("/playlists/1")).json() == {**created, "songs": []}

    patched = await client.patch("/playlists/1", json={"name": "Road", "description": None})
    assert patched.status_code == 200
    assert patched.json()["name"] == "Road"
    assert patched.json()["description"] is None

    assert (await client.delete("/playlists/1")).status_code == 204
    assert (await client.get("/playlists/1")).status_code == 404
    assert (await client.get("/playlists")).json() == []


async def test_duplicate_name_is_409(client: AsyncClient) -> None:
    await _playlist(client, "Mix")
    other = await _playlist(client, "Other")

    created = await client.post("/playlists", json={"name": "Mix"})
    renamed = await client.patch(f"/playlists/{other['id']}", json={"name": "Mix"})

    assert created.status_code == 409
    assert renamed.status_code == 409
    assert renamed.json() == {"detail": "Playlist name already exists"}
    assert [p["name"] for p in (await client.get("/playlists")).json()] == ["Mix", "Other"]


async def test_invalid_playlist_is_422(client: AsyncClient) -> None:
    assert (await client.post("/playlists", json={"name": " "})).status_code == 422
    assert (await client.post("/playlists", json={})).status_code == 422


@pytest.mark.parametrize("method", ["get", "patch", "delete"])
async def test_missing_playlist_is_404(client: AsyncClient, method: str) -> None:
    kwargs = {"json": {"name": "x"}} if method == "patch" else {}

    response = await client.request(method, "/playlists/999", **kwargs)

    assert response.status_code == 404
    assert response.json() == {"detail": "Playlist 999 not found"}


async def test_add_song_is_idempotent_and_listed_by_id(client: AsyncClient) -> None:
    first = await _song(client, "First")
    second = await _song(client, "Second")
    await _playlist(client)

    for song in (second, first, second):
        assert (await client.put(f"/playlists/1/songs/{song['id']}")).status_code == 204

    detail = (await client.get("/playlists/1")).json()
    assert detail["songs_count"] == 2
    assert [song["name"] for song in detail["songs"]] == ["First", "Second"]
    assert detail["songs"][0]["artist"] == "Band"
    assert (await client.get("/playlists")).json()[0]["songs_count"] == 2


async def test_add_song_404s(client: AsyncClient) -> None:
    song = await _song(client, "First")
    await _playlist(client)

    no_playlist = await client.put(f"/playlists/999/songs/{song['id']}")
    no_song = await client.put("/playlists/1/songs/999")

    assert no_playlist.status_code == 404
    assert no_song.status_code == 404
    assert no_song.json() == {"detail": "Song 999 not found"}


async def test_remove_song_then_404(client: AsyncClient) -> None:
    song = await _song(client, "First")
    await _playlist(client)
    await client.put(f"/playlists/1/songs/{song['id']}")

    assert (await client.delete(f"/playlists/1/songs/{song['id']}")).status_code == 204
    assert (await client.delete(f"/playlists/1/songs/{song['id']}")).status_code == 404
    assert (await client.delete("/playlists/999/songs/1")).status_code == 404
    assert (await client.get("/playlists/1")).json()["songs"] == []
    assert (await client.get(f"/songs/{song['id']}")).status_code == 200


async def test_deleting_song_removes_it_from_playlists(client: AsyncClient) -> None:
    kept = await _song(client, "Kept")
    gone = await _song(client, "Gone")
    await _playlist(client)
    await client.put(f"/playlists/1/songs/{kept['id']}")
    await client.put(f"/playlists/1/songs/{gone['id']}")

    assert (await client.delete(f"/songs/{gone['id']}")).status_code == 204

    detail = (await client.get("/playlists/1")).json()
    assert detail["songs_count"] == 1
    assert [song["name"] for song in detail["songs"]] == ["Kept"]


async def test_deleting_playlist_keeps_songs(client: AsyncClient) -> None:
    song = await _song(client, "First")
    await _playlist(client)
    await client.put(f"/playlists/1/songs/{song['id']}")

    assert (await client.delete("/playlists/1")).status_code == 204

    assert (await client.get(f"/songs/{song['id']}")).status_code == 200
