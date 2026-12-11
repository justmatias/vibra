import pytest

from vibra.domain import EnrichedTrack, IndexedTrack, SearchResults
from vibra.infrastructure import VectorDBRepository


@pytest.mark.asyncio
@pytest.mark.vcr
async def test_add_indexes_track_when_vibe_is_present(
    vectordb_repository: VectorDBRepository,
    enriched_track_with_vibe: EnrichedTrack,
) -> None:
    initial_count = vectordb_repository.collection.count()
    await vectordb_repository.add(enriched_track_with_vibe)

    assert vectordb_repository.collection.count() == initial_count + 1
    result = vectordb_repository.collection.get(ids=[enriched_track_with_vibe.track_id])
    assert len(result["ids"]) == 1
    assert result["ids"][0] == enriched_track_with_vibe.track_id
    assert result["metadatas"][0]["track_id"] == enriched_track_with_vibe.track_id


@pytest.mark.asyncio
async def test_add_skips_track_when_vibe_is_missing(
    vectordb_repository: VectorDBRepository,
    enriched_track_without_vibe: EnrichedTrack,
) -> None:
    initial_count = vectordb_repository.collection.count()
    await vectordb_repository.add(enriched_track_without_vibe)

    assert vectordb_repository.collection.count() == initial_count


@pytest.mark.asyncio
@pytest.mark.vcr
async def test_add_indexes_tracks_with_vibes_when_batch_is_mixed(
    vectordb_repository: VectorDBRepository,
    enriched_tracks_batch: list[EnrichedTrack],
) -> None:
    initial_count = vectordb_repository.collection.count()
    await vectordb_repository.add_many(enriched_tracks_batch)
    assert vectordb_repository.collection.count() == initial_count + 2


@pytest.mark.asyncio
@pytest.mark.vcr
@pytest.mark.usefixtures("_populate_with_single_track")
async def test_delete_removes_track_when_id_exists(
    vectordb_repository: VectorDBRepository,
    enriched_track_with_vibe: EnrichedTrack,
) -> None:
    result = vectordb_repository.collection.get(ids=[enriched_track_with_vibe.track_id])
    assert len(result["ids"]) == 1

    await vectordb_repository.delete([enriched_track_with_vibe.track_id])
    result = vectordb_repository.collection.get(ids=[enriched_track_with_vibe.track_id])
    assert len(result["ids"]) == 0


@pytest.mark.asyncio
@pytest.mark.vcr
@pytest.mark.usefixtures("_populate_with_batch")
async def test_delete_removes_tracks_when_multiple_ids_exist(
    vectordb_repository: VectorDBRepository,
    enriched_tracks_batch: list[EnrichedTrack],
) -> None:
    track_ids = [
        track.track_id for track in enriched_tracks_batch if track.vibe_description
    ]

    await vectordb_repository.delete(track_ids)
    result = vectordb_repository.collection.get(ids=track_ids)

    assert len(result["ids"]) == 0


@pytest.mark.asyncio
@pytest.mark.vcr
@pytest.mark.usefixtures("_populate_with_search_tracks")
async def test_search_finds_tracks_when_collection_has_matches(
    vectordb_repository: VectorDBRepository,
) -> None:
    results = await vectordb_repository.search(
        "sad songs about heartbreak", n_results=3
    )

    assert isinstance(results, SearchResults)
    assert results.total_results > 0
    assert len(results.results) > 0


@pytest.mark.asyncio
@pytest.mark.vcr
@pytest.mark.usefixtures("_populate_with_search_tracks")
async def test_search_caps_results_when_limit_is_set(
    vectordb_repository: VectorDBRepository,
) -> None:
    results = await vectordb_repository.search("energetic music", n_results=2)

    assert results.total_results <= 2


@pytest.mark.asyncio
@pytest.mark.vcr
async def test_search_returns_no_results_when_collection_is_empty(
    vectordb_repository: VectorDBRepository,
) -> None:
    results = await vectordb_repository.search("any query", n_results=10)

    assert isinstance(results, SearchResults)
    assert results.total_results == 0


@pytest.mark.asyncio
@pytest.mark.vcr
@pytest.mark.usefixtures("_populate_with_search_tracks")
async def test_search_returns_metadata_when_tracks_match(
    vectordb_repository: VectorDBRepository,
) -> None:
    results = await vectordb_repository.search("happy upbeat songs", n_results=3)

    if results.total_results > 0:
        first = results.results[0]
        assert first.track_id
        assert first.track_name is not None
        assert first.artist_names is not None
        assert first.album_name is not None


@pytest.mark.asyncio
@pytest.mark.vcr
@pytest.mark.usefixtures("_populate_with_batch")
async def test_list_returns_indexed_tracks_when_collection_has_tracks(
    vectordb_repository: VectorDBRepository,
) -> None:
    results = await vectordb_repository.list_all()
    assert len(results) > 0
    assert all(isinstance(t, IndexedTrack) for t in results)


@pytest.mark.asyncio
@pytest.mark.vcr
@pytest.mark.usefixtures("_populate_with_batch")
async def test_count_returns_positive_total_when_tracks_exist(
    vectordb_repository: VectorDBRepository,
) -> None:
    count = await vectordb_repository.count()
    assert count > 0


@pytest.mark.asyncio
async def test_count_returns_zero_when_collection_is_empty(
    vectordb_repository: VectorDBRepository,
) -> None:
    count = await vectordb_repository.count()
    assert count == 0


@pytest.mark.asyncio
@pytest.mark.vcr
async def test_existing_ids_returns_only_indexed_ids_when_some_are_missing(
    vectordb_repository: VectorDBRepository,
    enriched_track_with_vibe: EnrichedTrack,
) -> None:
    track_ids = [enriched_track_with_vibe.track_id, "missing-track-id"]
    assert await vectordb_repository.existing_ids(track_ids) == set()

    await vectordb_repository.add(enriched_track_with_vibe)

    assert await vectordb_repository.existing_ids(track_ids) == {
        enriched_track_with_vibe.track_id
    }


@pytest.mark.asyncio
async def test_existing_ids_returns_empty_set_when_no_ids_are_given(
    vectordb_repository: VectorDBRepository,
) -> None:
    assert await vectordb_repository.existing_ids([]) == set()
