import pytest
from pydantic import ValidationError

from app.models import PlaylistCreate, PlaylistUpdate, SongCreate, SongUpdate

pytestmark = pytest.mark.unit


def test_create_accepts_valid_payload() -> None:
    song = SongCreate(name="Yesterday", artist="The Beatles", description="A ballad.")

    assert (song.name, song.artist, song.description) == (
        "Yesterday",
        "The Beatles",
        "A ballad.",
    )


def test_create_description_is_optional() -> None:
    assert SongCreate(name="Yesterday", artist="The Beatles").description is None


def test_create_strips_whitespace() -> None:
    song = SongCreate(name="  Yesterday ", artist=" The Beatles  ", description="  text ")

    assert (song.name, song.artist, song.description) == ("Yesterday", "The Beatles", "text")


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "Yesterday"},
        {"artist": "The Beatles"},
        {"name": "", "artist": "The Beatles"},
        {"name": "Yesterday", "artist": ""},
        {"name": "   ", "artist": "The Beatles"},
        {"name": "Yesterday", "artist": "   "},
    ],
)
def test_create_rejects_invalid_payload(payload: dict[str, str]) -> None:
    with pytest.raises(ValidationError):
        SongCreate(**payload)


def test_update_is_partial() -> None:
    update = SongUpdate(name="Help!")

    assert update.model_dump(exclude_unset=True) == {"name": "Help!"}


@pytest.mark.parametrize("field", ["name", "artist"])
def test_update_rejects_empty_text(field: str) -> None:
    with pytest.raises(ValidationError):
        SongUpdate(**{field: ""})


def test_playlist_create_requires_name() -> None:
    with pytest.raises(ValidationError):
        PlaylistCreate(name=" ")

    assert PlaylistCreate(name=" Mix ").name == "Mix"


def test_playlist_update_is_partial() -> None:
    assert PlaylistUpdate(description="x").model_dump(exclude_unset=True) == {"description": "x"}
