from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import Select, delete, func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from ..models import (
    Playlist,
    PlaylistCreate,
    PlaylistDetail,
    PlaylistPublic,
    PlaylistSong,
    PlaylistUpdate,
    Song,
)
from ..song_queries import song_rows, to_public
from .session_dependency import SessionDep

playlists_router = APIRouter(prefix="/playlists", tags=["playlists"])


def _playlist_rows() -> Select[tuple[Playlist, int]]:
    return (
        select(Playlist, func.count(PlaylistSong.song_id))
        .outerjoin(PlaylistSong, PlaylistSong.playlist_id == Playlist.id)
        .group_by(Playlist.id)
    )


def _to_public(playlist: Playlist, songs_count: int) -> PlaylistPublic:
    return PlaylistPublic(
        id=playlist.id,
        name=playlist.name,
        description=playlist.description,
        songs_count=songs_count,
    )


def _playlist_not_found(playlist_id: int) -> HTTPException:
    return HTTPException(status.HTTP_404_NOT_FOUND, f"Playlist {playlist_id} not found")


async def _get_playlist_or_404(session: AsyncSession, playlist_id: int) -> Playlist:
    playlist = await session.get(Playlist, playlist_id)
    if playlist is None:
        raise _playlist_not_found(playlist_id)
    return playlist


async def _get_detail_or_404(session: AsyncSession, playlist_id: int) -> PlaylistDetail:
    row = (await session.exec(_playlist_rows().where(Playlist.id == playlist_id))).first()
    if row is None:
        raise _playlist_not_found(playlist_id)
    song_rows_ = (
        await session.exec(
            song_rows()
            .join(PlaylistSong, PlaylistSong.song_id == Song.id)
            .where(PlaylistSong.playlist_id == playlist_id)
            .order_by(Song.id)
        )
    ).all()
    songs = [to_public(song, artist_name) for song, artist_name in song_rows_]
    return PlaylistDetail(**_to_public(*row).model_dump(), songs=songs)


async def _commit_unique(session: AsyncSession) -> None:
    try:
        await session.commit()
    except IntegrityError as error:
        await session.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Playlist name already exists") from error


@playlists_router.get("", response_model=list[PlaylistPublic])
async def list_playlists(session: SessionDep) -> list[PlaylistPublic]:
    rows = (await session.exec(_playlist_rows().order_by(Playlist.id))).all()
    return [_to_public(playlist, count) for playlist, count in rows]


@playlists_router.post("", response_model=PlaylistPublic, status_code=status.HTTP_201_CREATED)
async def create_playlist(payload: PlaylistCreate, session: SessionDep) -> PlaylistPublic:
    playlist = Playlist(name=payload.name, description=payload.description or None)
    session.add(playlist)
    await _commit_unique(session)
    await session.refresh(playlist)
    return _to_public(playlist, 0)


@playlists_router.get("/{playlist_id}", response_model=PlaylistDetail)
async def get_playlist(playlist_id: int, session: SessionDep) -> PlaylistDetail:
    return await _get_detail_or_404(session, playlist_id)


@playlists_router.patch("/{playlist_id}", response_model=PlaylistDetail)
async def update_playlist(
    playlist_id: int, payload: PlaylistUpdate, session: SessionDep
) -> PlaylistDetail:
    playlist = await _get_playlist_or_404(session, playlist_id)
    changes = payload.model_dump(exclude_unset=True)
    if changes.get("name") is not None:
        playlist.name = changes["name"]
    if "description" in changes:
        playlist.description = changes["description"] or None
    session.add(playlist)
    await _commit_unique(session)
    return await _get_detail_or_404(session, playlist_id)


@playlists_router.delete("/{playlist_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_playlist(playlist_id: int, session: SessionDep) -> Response:
    await session.delete(await _get_playlist_or_404(session, playlist_id))
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@playlists_router.put("/{playlist_id}/songs/{song_id}", status_code=status.HTTP_204_NO_CONTENT)
async def add_song_to_playlist(playlist_id: int, song_id: int, session: SessionDep) -> Response:
    await _get_playlist_or_404(session, playlist_id)
    if await session.get(Song, song_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Song {song_id} not found")
    await session.exec(
        insert(PlaylistSong)
        .values(playlist_id=playlist_id, song_id=song_id)
        .on_conflict_do_nothing()
    )
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@playlists_router.delete("/{playlist_id}/songs/{song_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_song_from_playlist(
    playlist_id: int, song_id: int, session: SessionDep
) -> Response:
    result = await session.exec(
        delete(PlaylistSong).where(
            PlaylistSong.playlist_id == playlist_id, PlaylistSong.song_id == song_id
        )
    )
    if result.rowcount == 0:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, f"Song {song_id} is not in playlist {playlist_id}"
        )
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
