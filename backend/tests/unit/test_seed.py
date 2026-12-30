import pytest

from app.models import PlaylistCreate, SongCreate
from app.seed_data import PLAYLISTS, SONGS

pytestmark = pytest.mark.unit


def test_seed_has_fifty_songs() -> None:
    assert len(SONGS) == 50


def test_seed_pairs_are_unique() -> None:
    assert len({(name, artist) for name, artist, _ in SONGS}) == len(SONGS)


def test_seed_song_names_are_unique() -> None:
    assert len({name for name, _, _ in SONGS}) == len(SONGS)


@pytest.mark.parametrize(("name", "artist", "description"), SONGS)
def test_seed_song_is_valid(name: str, artist: str, description: str) -> None:
    song = SongCreate(name=name, artist=artist, description=description)

    assert (song.name, song.artist, song.description) == (name, artist, description)
    assert len(name) <= 40
    assert 20 <= len(description) <= 120


def test_seed_has_three_playlists() -> None:
    assert [name for name, _, _ in PLAYLISTS] == ["Road Trip", "Late Night Jazz", "90s Rock"]


@pytest.mark.parametrize(("name", "description", "song_names"), PLAYLISTS)
def test_seed_playlist_is_valid(name: str, description: str, song_names: list[str]) -> None:
    known = {song_name for song_name, _, _ in SONGS}

    assert PlaylistCreate(name=name, description=description).name == name
    assert 6 <= len(song_names) <= 10
    assert len(set(song_names)) == len(song_names)
    assert set(song_names) <= known
