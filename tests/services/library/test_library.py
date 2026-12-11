import pytest

from vibra.domain import EnrichedTrack
from vibra.services import LibraryService


@pytest.mark.asyncio
@pytest.mark.usefixtures("_populate_library")
async def test_count_returns_number_of_tracks_when_library_is_populated(
    library_service: LibraryService,
    indexed_tracks: list[EnrichedTrack],
) -> None:
    assert await library_service.count() == len(indexed_tracks)


@pytest.mark.asyncio
@pytest.mark.usefixtures("_populate_library")
async def test_list_tracks_returns_every_track_when_library_is_populated(
    library_service: LibraryService,
    indexed_tracks: list[EnrichedTrack],
) -> None:
    tracks = await library_service.list_tracks()

    assert {track.id for track in tracks} == {
        track.track_id for track in indexed_tracks
    }


@pytest.mark.asyncio
@pytest.mark.usefixtures("_populate_library")
async def test_clear_deletes_every_track_when_library_is_populated(
    library_service: LibraryService,
    indexed_tracks: list[EnrichedTrack],
) -> None:
    assert await library_service.count() == len(indexed_tracks)

    deleted = await library_service.clear()

    assert deleted == len(indexed_tracks)
    assert await library_service.count() == 0
    assert await library_service.list_tracks() == []


@pytest.mark.asyncio
async def test_clear_deletes_nothing_when_library_is_empty(
    library_service: LibraryService,
) -> None:
    assert await library_service.clear() == 0
    assert await library_service.count() == 0
