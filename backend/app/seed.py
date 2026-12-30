import asyncio
import logging

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from .database import Database
from .models import Artist, Playlist, PlaylistSong, Song
from .seed_data import PLAYLISTS, SONGS
from .settings import Settings


async def seed_songs(database: Database) -> int:
    async with database.session() as session:
        if (await session.exec(select(Song.id).limit(1))).first() is not None:
            return 0
        artists = await _add_artists(session)
        songs = {
            name: Song(name=name, description=description, artist_id=artists[artist].id)
            for name, artist, description in SONGS
        }
        session.add_all(songs.values())
        await session.flush()
        for name, description, song_names in PLAYLISTS:
            playlist = Playlist(name=name, description=description)
            session.add(playlist)
            await session.flush()
            session.add_all(
                PlaylistSong(playlist_id=playlist.id, song_id=songs[song_name].id)
                for song_name in song_names
            )
        await session.commit()
    return len(SONGS)


async def _add_artists(session: AsyncSession) -> dict[str, Artist]:
    existing = {artist.name: artist for artist in (await session.exec(select(Artist))).all()}
    for _, artist_name, _ in SONGS:
        if artist_name not in existing:
            existing[artist_name] = Artist(name=artist_name)
            session.add(existing[artist_name])
    await session.flush()
    return existing


async def main() -> None:
    database = Database(Settings.from_env().database_url)
    try:
        inserted = await seed_songs(database)
    finally:
        await database.dispose()
    if inserted:
        logging.info("Seeded %d songs and %d playlists", inserted, len(PLAYLISTS))
    else:
        logging.info("Table song is not empty, seed skipped")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    asyncio.run(main())
