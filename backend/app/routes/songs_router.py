from fastapi import APIRouter, HTTPException, Response, status
from sqlmodel.ext.asyncio.session import AsyncSession

from ..models import Song, SongCreate, SongPublic, SongUpdate
from ..song_queries import (
    SongSort,
    SortOrder,
    get_or_create_artist,
    search_songs,
    song_rows,
    to_public,
)
from .session_dependency import SessionDep

songs_router = APIRouter(prefix="/songs", tags=["songs"])


def _not_found(song_id: int) -> HTTPException:
    return HTTPException(status.HTTP_404_NOT_FOUND, f"Song {song_id} not found")


async def _get_song_or_404(session: AsyncSession, song_id: int) -> Song:
    song = await session.get(Song, song_id)
    if song is None:
        raise _not_found(song_id)
    return song


async def _get_public_or_404(session: AsyncSession, song_id: int) -> SongPublic:
    row = (await session.exec(song_rows().where(Song.id == song_id))).first()
    if row is None:
        raise _not_found(song_id)
    return to_public(*row)


@songs_router.post("", response_model=SongPublic, status_code=status.HTTP_201_CREATED)
async def create_song(payload: SongCreate, session: SessionDep) -> SongPublic:
    artist = await get_or_create_artist(session, payload.artist)
    song = Song(name=payload.name, description=payload.description or None, artist_id=artist.id)
    session.add(song)
    await session.commit()
    await session.refresh(song)
    return to_public(song, artist.name)


@songs_router.get("", response_model=list[SongPublic])
async def list_songs(
    session: SessionDep,
    sort: SongSort = SongSort.id,
    order: SortOrder = SortOrder.asc,
    q: str = "",
) -> list[SongPublic]:
    return await search_songs(session, q=q, sort=sort, order=order)


@songs_router.get("/{song_id}", response_model=SongPublic)
async def get_song(song_id: int, session: SessionDep) -> SongPublic:
    return await _get_public_or_404(session, song_id)


@songs_router.patch("/{song_id}", response_model=SongPublic)
async def update_song(song_id: int, payload: SongUpdate, session: SessionDep) -> SongPublic:
    song = await _get_song_or_404(session, song_id)
    changes = payload.model_dump(exclude_unset=True)
    if changes.get("name") is not None:
        song.name = changes["name"]
    if "description" in changes:
        song.description = changes["description"] or None
    if changes.get("artist") is not None:
        song.artist_id = (await get_or_create_artist(session, changes["artist"])).id
    session.add(song)
    await session.commit()
    return await _get_public_or_404(session, song_id)


@songs_router.delete("/{song_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_song(song_id: int, session: SessionDep) -> Response:
    await session.delete(await _get_song_or_404(session, song_id))
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
