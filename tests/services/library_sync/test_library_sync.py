from unittest.mock import patch

import pytest

from vibra.domain import EnrichedTrack, SavedTrack, SyncProgress, SyncTrackResult
from vibra.injections import TestContainer
from vibra.services import LibrarySyncService


@pytest.mark.asyncio
async def test_sync_library_yields_progress_and_tracks_when_tracks_are_new(
    library_sync_service: LibrarySyncService,
) -> None:
    results = [item async for item in library_sync_service.sync_library(limit=3)]

    assert any(isinstance(r, SyncProgress) for r in results)
    assert any(isinstance(r, SyncTrackResult) and r.indexed for r in results)


@pytest.mark.asyncio
async def test_sync_library_increments_progress_when_syncing_multiple_tracks(
    library_sync_service: LibrarySyncService,
) -> None:
    results = [item async for item in library_sync_service.sync_library(limit=3)]

    progress_updates = [r for r in results if isinstance(r, SyncProgress)]

    assert len(progress_updates) == 3
    assert progress_updates[0].current == 1
    assert progress_updates[1].current == 2
    assert progress_updates[2].current == 3
    assert all(p.total == 3 for p in progress_updates)


@pytest.mark.asyncio
async def test_sync_library_enriches_all_tracks_when_none_are_indexed(
    library_sync_service: LibrarySyncService,
) -> None:
    results = [item async for item in library_sync_service.sync_library(limit=3)]

    enriched_tracks = [
        r.enriched_track for r in results if isinstance(r, SyncTrackResult) and r.indexed
    ]

    assert len(enriched_tracks) == 3
    assert all(t.has_lyrics for t in enriched_tracks)
    assert all(t.vibe_description for t in enriched_tracks)


@pytest.mark.asyncio
async def test_sync_library_skips_enrichment_when_tracks_are_already_indexed(
    library_sync_service: LibrarySyncService,
) -> None:
    async for _ in library_sync_service.sync_library(limit=3):
        pass

    results = [item async for item in library_sync_service.sync_library(limit=3)]

    assert len([r for r in results if isinstance(r, SyncProgress)]) == 3
    assert not any(isinstance(r, SyncTrackResult) for r in results)


@pytest.mark.asyncio
@pytest.mark.usefixtures("_configure_mixed_sync")
async def test_sync_library_reports_new_additions_when_a_track_has_no_vibe(
    *,
    library_sync_service: LibrarySyncService,
    test_container: TestContainer,
    realistic_liked_songs: list[SavedTrack],
) -> None:
    collection = test_container.infrastructure.vectordb_repository().collection
    indexed_track, skipped_track = realistic_liked_songs[:2]
    assert collection.get(include=[])["ids"] == []

    results = [item async for item in library_sync_service.sync_library(limit=2)]
    outcomes = [result for result in results if isinstance(result, SyncTrackResult)]

    progress = [result.current for result in results if isinstance(result, SyncProgress)]
    assert progress == [1, 2]
    assert [result.enriched_track.track_id for result in outcomes if result.indexed] == [
        indexed_track.track_id
    ]
    skipped = [result.enriched_track for result in outcomes if not result.indexed]
    assert [track.track_id for track in skipped] == [skipped_track.track_id]
    assert skipped[0].vibe_description is None
    assert collection.get(include=[])["ids"] == [indexed_track.track_id]

    rerun = [item async for item in library_sync_service.sync_library(limit=2)]

    rerun_progress = [
        result.current for result in rerun if isinstance(result, SyncProgress)
    ]
    assert rerun_progress == [1, 2]
    assert not any(
        isinstance(result, SyncTrackResult) and result.indexed for result in rerun
    )
    assert collection.get(include=[])["ids"] == [indexed_track.track_id]


def test_enriched_track_matches_lyrics_flag_when_lyrics_vary(
    enriched_track_with_lyrics: EnrichedTrack,
    enriched_track_without_lyrics: EnrichedTrack,
) -> None:
    assert enriched_track_with_lyrics.has_lyrics
    assert len(enriched_track_with_lyrics.lyrics) > 0

    assert not enriched_track_without_lyrics.has_lyrics
    assert not enriched_track_without_lyrics.lyrics


@pytest.mark.asyncio
async def test_sync_library_queries_store_once_when_syncing_multiple_tracks(
    test_container: TestContainer,
    library_sync_service: LibrarySyncService,
) -> None:
    collection = test_container.infrastructure.vectordb_repository().collection
    with patch.object(collection, "get", wraps=collection.get) as get_spy:
        async for _ in library_sync_service.sync_library(limit=3):
            pass

    get_spy.assert_called_once()
