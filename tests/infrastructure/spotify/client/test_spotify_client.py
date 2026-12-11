import pytest

from vibra.domain import SavedTrack, SpotifyArtist, SpotifyUser
from vibra.infrastructure import SpotifyClient


@pytest.mark.asyncio
@pytest.mark.vcr
async def test_current_user_returns_spotify_user_when_request_succeeds(
    spotify_client: SpotifyClient,
) -> None:
    user = await spotify_client.current_user()
    assert isinstance(user, SpotifyUser)


@pytest.mark.asyncio
@pytest.mark.vcr
async def test_read_liked_songs_respects_limit_when_max_tracks_is_set(
    spotify_client: SpotifyClient,
) -> None:
    tracks = []
    async for track in spotify_client.read_liked_songs(max_tracks=10):
        tracks.append(track)
    assert all(isinstance(track, SavedTrack) for track in tracks)
    assert len(tracks) <= 10


@pytest.mark.asyncio
@pytest.mark.vcr
async def test_get_artists_returns_each_artist_when_ids_are_provided(
    spotify_client: SpotifyClient, artist_ids: list[str]
) -> None:
    artists = await spotify_client.get_artists(artist_ids)
    assert len(artists) == len(artist_ids)
    assert all(isinstance(artist, SpotifyArtist) for artist in artists)
