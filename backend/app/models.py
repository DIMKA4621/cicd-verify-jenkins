from sqlalchemy import Text
from sqlmodel import Field, SQLModel


class Artist(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(min_length=1, unique=True)


class SongBase(SQLModel):
    name: str = Field(min_length=1)
    description: str | None = Field(default=None, sa_type=Text)


class Song(SongBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    artist_id: int = Field(foreign_key="artist.id", ondelete="RESTRICT")


class SongCreate(SongBase):
    model_config = {"str_strip_whitespace": True}

    artist: str = Field(min_length=1)


class SongPublic(SongBase):
    id: int
    artist: str
    artist_id: int


class SongUpdate(SQLModel):
    model_config = {"str_strip_whitespace": True}

    name: str | None = Field(default=None, min_length=1)
    artist: str | None = Field(default=None, min_length=1)
    description: str | None = None


class ArtistPublic(SQLModel):
    id: int
    name: str
    songs_count: int


class PlaylistBase(SQLModel):
    description: str | None = Field(default=None, sa_type=Text)


class Playlist(PlaylistBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(min_length=1, unique=True)


class PlaylistSong(SQLModel, table=True):
    __tablename__ = "playlist_song"

    playlist_id: int = Field(foreign_key="playlist.id", primary_key=True, ondelete="CASCADE")
    song_id: int = Field(foreign_key="song.id", primary_key=True, ondelete="CASCADE")


class PlaylistCreate(PlaylistBase):
    model_config = {"str_strip_whitespace": True}

    name: str = Field(min_length=1)


class PlaylistUpdate(SQLModel):
    model_config = {"str_strip_whitespace": True}

    name: str | None = Field(default=None, min_length=1)
    description: str | None = None


class PlaylistPublic(PlaylistBase):
    id: int
    name: str
    songs_count: int


class PlaylistDetail(PlaylistPublic):
    songs: list[SongPublic]
