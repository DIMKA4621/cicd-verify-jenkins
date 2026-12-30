from enum import StrEnum

from sqlalchemy import Select, func, or_
from sqlalchemy.dialects.postgresql import insert
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from .models import Artist, Song, SongPublic


class SongSort(StrEnum):
    id = "id"
    name = "name"
    artist = "artist"


class SortOrder(StrEnum):
    asc = "asc"
    desc = "desc"


SORT_KEYS = {
    SongSort.id: Song.id,
    SongSort.name: func.lower(Song.name),
    SongSort.artist: func.lower(Artist.name),
}


def song_rows() -> Select[tuple[Song, str]]:
    return select(Song, Artist.name).join(Artist, Song.artist_id == Artist.id)


def to_public(song: Song, artist_name: str) -> SongPublic:
    return SongPublic(
        id=song.id,
        name=song.name,
        description=song.description,
        artist=artist_name,
        artist_id=song.artist_id,
    )


async def search_songs(
    session: AsyncSession, *, q: str, sort: SongSort, order: SortOrder
) -> list[SongPublic]:
    statement = song_rows()
    needle = q.strip()
    if needle:
        escaped = needle.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        pattern = f"%{escaped}%"
        statement = statement.where(
            or_(Song.name.ilike(pattern, escape="\\"), Artist.name.ilike(pattern, escape="\\"))
        )
    key = SORT_KEYS[sort]
    key = key.desc() if order is SortOrder.desc else key.asc()
    rows = (await session.exec(statement.order_by(key, Song.id))).all()
    return [to_public(song, artist_name) for song, artist_name in rows]


async def get_or_create_artist(session: AsyncSession, name: str) -> Artist:
    await session.exec(insert(Artist).values(name=name).on_conflict_do_nothing())
    return (await session.exec(select(Artist).where(Artist.name == name))).one()
