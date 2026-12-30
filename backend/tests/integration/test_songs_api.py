import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.integration

SONG = {"name": "Yesterday", "artist": "The Beatles", "description": "A ballad."}


async def _create(client: AsyncClient, payload: dict | None = None) -> dict:
    response = await client.post("/songs", json=payload or SONG)
    assert response.status_code == 201
    return response.json()


async def _names(client: AsyncClient, **params: str) -> list[str]:
    response = await client.get("/songs", params=params)
    assert response.status_code == 200
    return [song["name"] for song in response.json()]


async def test_crud_full_cycle(client: AsyncClient) -> None:
    created = await _create(client)
    assert created == {"id": 1, "artist_id": 1, **SONG}

    assert (await client.get("/songs/1")).json() == created
    assert (await client.get("/songs")).json() == [created]

    patched = await client.patch("/songs/1", json={"name": "Help!"})
    assert patched.status_code == 200
    assert patched.json() == {**created, "name": "Help!"}

    assert (await client.delete("/songs/1")).status_code == 204
    assert (await client.get("/songs/1")).status_code == 404
    assert (await client.get("/songs")).json() == []


async def test_description_is_optional(client: AsyncClient) -> None:
    created = await _create(client, {"name": "Help!", "artist": "The Beatles"})

    assert created["description"] is None


async def test_same_artist_is_not_duplicated(client: AsyncClient) -> None:
    first = await _create(client)
    second = await _create(client, {"name": "Help!", "artist": "The Beatles"})

    assert first["artist_id"] == second["artist_id"]
    artists = (await client.get("/artists")).json()
    assert artists == [{"id": first["artist_id"], "name": "The Beatles", "songs_count": 2}]


async def test_patch_changes_artist(client: AsyncClient) -> None:
    created = await _create(client)

    patched = (await client.patch("/songs/1", json={"artist": "Wings"})).json()

    assert patched["artist"] == "Wings"
    assert patched["artist_id"] != created["artist_id"]
    counts = {a["name"]: a["songs_count"] for a in (await client.get("/artists")).json()}
    assert counts == {"The Beatles": 0, "Wings": 1}


async def test_patch_to_existing_artist_reuses_it(client: AsyncClient) -> None:
    await _create(client)
    other = await _create(client, {"name": "Maybe I'm Amazed", "artist": "Wings"})

    patched = (await client.patch("/songs/1", json={"artist": "Wings"})).json()

    assert patched["artist_id"] == other["artist_id"]


async def test_patch_null_name_is_ignored_and_null_description_clears(
    client: AsyncClient,
) -> None:
    await _create(client)

    response = await client.patch("/songs/1", json={"name": None, "description": None})

    assert response.status_code == 200
    assert response.json()["name"] == "Yesterday"
    assert response.json()["description"] is None


@pytest.mark.parametrize("method", ["get", "patch", "delete"])
async def test_missing_song_is_404(client: AsyncClient, method: str) -> None:
    kwargs = {"json": {"name": "x"}} if method == "patch" else {}

    response = await client.request(method, "/songs/999", **kwargs)

    assert response.status_code == 404
    assert response.json() == {"detail": "Song 999 not found"}


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "Yesterday"},
        {"name": "", "artist": "x"},
        {"name": "x", "artist": "  "},
        {"name": 1, "artist": []},
    ],
)
async def test_create_rejects_invalid_payload(client: AsyncClient, payload: dict) -> None:
    response = await client.post("/songs", json=payload)

    assert response.status_code == 422
    assert (await client.get("/songs")).json() == []
    assert (await client.get("/artists")).json() == []


async def test_non_numeric_id_is_422(client: AsyncClient) -> None:
    assert (await client.get("/songs/abc")).status_code == 422


@pytest.fixture
async def library(client: AsyncClient) -> None:
    for name, artist in [("apple", "Zed"), ("Banana", "yak"), ("cherry", "Xi")]:
        await _create(client, {"name": name, "artist": artist})


SORTED_NAMES = {
    ("id", "asc"): ["apple", "Banana", "cherry"],
    ("id", "desc"): ["cherry", "Banana", "apple"],
    ("name", "asc"): ["apple", "Banana", "cherry"],
    ("name", "desc"): ["cherry", "Banana", "apple"],
    ("artist", "asc"): ["cherry", "Banana", "apple"],
    ("artist", "desc"): ["apple", "Banana", "cherry"],
}


@pytest.mark.usefixtures("library")
@pytest.mark.parametrize(("sort", "order"), list(SORTED_NAMES))
async def test_sorting(client: AsyncClient, sort: str, order: str) -> None:
    assert await _names(client, sort=sort, order=order) == SORTED_NAMES[(sort, order)]


@pytest.mark.usefixtures("library")
async def test_default_order_is_id_asc(client: AsyncClient) -> None:
    assert await _names(client) == ["apple", "Banana", "cherry"]


@pytest.mark.usefixtures("library")
@pytest.mark.parametrize(
    ("q", "expected"),
    [
        ("AN", ["Banana"]),
        ("zed", ["apple"]),
        ("YA", ["Banana"]),
        ("e", ["apple", "cherry"]),
        ("  xi ", ["cherry"]),
        ("nothing", []),
    ],
)
async def test_search_matches_name_and_artist_case_insensitively(
    client: AsyncClient, q: str, expected: list[str]
) -> None:
    assert await _names(client, q=q) == expected


@pytest.mark.usefixtures("library")
async def test_search_combines_with_sorting(client: AsyncClient) -> None:
    assert await _names(client, q="a", sort="name", order="desc") == ["Banana", "apple"]


async def test_search_treats_like_wildcards_literally(client: AsyncClient) -> None:
    await _create(client, {"name": "100% Pure", "artist": "Someone"})
    await _create(client, {"name": "Under_score", "artist": "Someone"})
    await _create(client, {"name": "Plain", "artist": "Someone"})

    assert await _names(client, q="%") == ["100% Pure"]
    assert await _names(client, q="_") == ["Under_score"]


@pytest.mark.parametrize(
    "params", [{"sort": "year"}, {"order": "up"}, {"sort": "", "order": "asc"}]
)
async def test_invalid_sort_or_order_is_422(client: AsyncClient, params: dict) -> None:
    assert (await client.get("/songs", params=params)).status_code == 422


async def test_health(client: AsyncClient) -> None:
    response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_version(client: AsyncClient) -> None:
    response = await client.get("/version")

    assert response.status_code == 200
    assert response.json() == {"version": "test"}
