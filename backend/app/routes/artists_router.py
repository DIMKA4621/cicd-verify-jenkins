from fastapi import APIRouter
from sqlalchemy import func
from sqlmodel import select

from ..models import Artist, ArtistPublic, Song
from .session_dependency import SessionDep

artists_router = APIRouter(prefix="/artists", tags=["artists"])


@artists_router.get("", response_model=list[ArtistPublic])
async def list_artists(session: SessionDep) -> list[ArtistPublic]:
    statement = (
        select(Artist, func.count(Song.id))
        .outerjoin(Song, Song.artist_id == Artist.id)
        .group_by(Artist.id)
        .order_by(func.lower(Artist.name), Artist.id)
    )
    rows = (await session.exec(statement)).all()
    return [
        ArtistPublic(id=artist.id, name=artist.name, songs_count=count) for artist, count in rows
    ]
