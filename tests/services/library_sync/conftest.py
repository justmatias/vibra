import pytest
from polyfactory.factories.pydantic_factory import ModelFactory

from vibra.domain import (
    EnrichedTrack,
    SavedTrack,
    SpotifyAlbum,
    SpotifyArtist,
    SpotifyTrack,
)
from vibra.injections import TestContainer
from vibra.services import LibrarySyncService


@pytest.fixture
def enriched_track_with_lyrics(
    enriched_track_factory: ModelFactory[EnrichedTrack],
    saved_track_factory: ModelFactory[SavedTrack],
) -> EnrichedTrack:
    return enriched_track_factory.build(
        track=saved_track_factory.build(),
        lyrics="Test lyrics content",
    )


@pytest.fixture
def enriched_track_without_lyrics(
    enriched_track_factory: ModelFactory[EnrichedTrack],
    saved_track_factory: ModelFactory[SavedTrack],
) -> EnrichedTrack:
    return enriched_track_factory.build(
        track=saved_track_factory.build(),
        lyrics="",
    )


@pytest.fixture
def realistic_liked_songs(
    saved_track_factory: ModelFactory[SavedTrack],
    spotify_track_factory: ModelFactory[SpotifyTrack],
    spotify_artist_factory: ModelFactory[SpotifyArtist],
    spotify_album_factory: ModelFactory[SpotifyAlbum],
) -> list[SavedTrack]:
    return [
        saved_track_factory.build(
            track=spotify_track_factory.build(
                name="Bohemian Rhapsody",
                artists=[
                    spotify_artist_factory.build(
                        name="Queen", genres=["rock", "classic rock"]
                    )
                ],
                album=spotify_album_factory.build(name="A Night at the Opera"),
                popularity=95,
            )
        ),
        saved_track_factory.build(
            track=spotify_track_factory.build(
                name="Stairway to Heaven",
                artists=[
                    spotify_artist_factory.build(
                        name="Led Zeppelin", genres=["rock", "hard rock"]
                    )
                ],
                album=spotify_album_factory.build(name="Led Zeppelin IV"),
                popularity=92,
            )
        ),
        saved_track_factory.build(
            track=spotify_track_factory.build(
                name="Hotel California",
                artists=[
                    spotify_artist_factory.build(
                        name="Eagles", genres=["rock", "country rock"]
                    )
                ],
                album=spotify_album_factory.build(name="Hotel California"),
                popularity=90,
            )
        ),
    ]


@pytest.fixture
def library_sync_service(
    test_container: TestContainer,
    realistic_liked_songs: list[SavedTrack],
) -> LibrarySyncService:
    test_container.infrastructure.spotify_client().tracks = realistic_liked_songs
    return test_container.services.library_sync_service()  # type: ignore[no-any-return]


@pytest.fixture
def _configure_mixed_sync(
    *,
    monkeypatch: pytest.MonkeyPatch,
    test_container: TestContainer,
    realistic_liked_songs: list[SavedTrack],
) -> None:
    track_with_lyrics = realistic_liked_songs[0]

    async def fetch_lyrics(*, title: str, artist: str) -> str:  # pylint: disable=unused-argument
        if title == track_with_lyrics.track.name:
            return "Lyrics for the indexed track"
        return ""

    monkeypatch.setattr(
        test_container.infrastructure.genius_client(), "fetch", fetch_lyrics
    )
