import asyncio

import pytest

from vibra.infrastructure import SpotifyAuthManager, SpotifyClient


@pytest.fixture
def spotify_token(record_mode: str) -> str:
    """Return a synthetic token for replay, or the cached login when recording cassettes."""
    if record_mode == "none":
        return "MOCKED_TOKEN"
    token = asyncio.run(SpotifyAuthManager().cached_token())
    if token is None:
        pytest.fail("Recording Spotify cassettes needs a cached login: sign in through the app first")
    return token.access_token


@pytest.fixture
def spotify_client(spotify_token: str) -> SpotifyClient:
    return SpotifyClient(access_token=spotify_token)


@pytest.fixture(
    params=[
        ["3TVXtAsR1Inumwj472S9r4"],  # Single artist (Drake)
        [
            "3TVXtAsR1Inumwj472S9r4",
            "1Xyo4u8uXC1ZmMpatF05PJ",
        ],  # Multiple artists (Drake, The Weeknd)
    ],
    ids=["single_artist", "multiple_artists"],
)
def artist_ids(request: pytest.FixtureRequest) -> list[str]:
    return request.param  # type: ignore[no-any-return]
