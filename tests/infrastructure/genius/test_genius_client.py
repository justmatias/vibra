import pytest

from vibra.infrastructure import GeniusClient


@pytest.mark.asyncio
@pytest.mark.vcr
async def test_fetch_returns_lyrics_when_song_matches(
    genius_client: GeniusClient,
    song_search_query: tuple[str, str],
) -> None:
    title, artist = song_search_query
    lyrics = await genius_client.fetch(title=title, artist=artist)
    assert isinstance(lyrics, str)
    assert len(lyrics) > 0
