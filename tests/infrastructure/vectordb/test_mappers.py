import pytest

from vibra.domain import EnrichedTrack, IndexedTrack, SearchResults
from vibra.infrastructure.vectordb.mappers import (
    chroma_get_to_indexed_tracks,
    chroma_query_to_results,
    enriched_to_metadata,
)


def test_enriched_to_metadata_maps_track_fields_when_track_is_enriched(
    enriched_track: EnrichedTrack,
) -> None:
    meta = enriched_to_metadata(enriched_track)

    assert meta["track_id"] == enriched_track.track_id
    assert meta["track_name"] == enriched_track.track.track.name
    assert meta["artist_names"] == enriched_track.track.track.artist_names
    assert meta["album_name"] == enriched_track.track.track.album.name
    assert meta["popularity"] == enriched_track.track.track.popularity


def test_chroma_query_to_results_maps_results_when_rows_are_present() -> None:
    raw: dict[str, list] = {
        "ids": [["track_1", "track_2"]],
        "documents": [["vibe one", "vibe two"]],
        "metadatas": [
            [
                {
                    "track_name": "Song A",
                    "artist_names": "Artist A",
                    "album_name": "Album A",
                    "popularity": 80,
                    "spotify_url": "https://spotify.com/a",
                    "genres": "rock",
                },
                {
                    "track_name": "Song B",
                    "artist_names": "Artist B",
                    "album_name": "Album B",
                    "popularity": 60,
                    "spotify_url": "https://spotify.com/b",
                    "genres": "pop",
                },
            ]
        ],
        "distances": [[0.1, 0.3]],
    }

    results = chroma_query_to_results("test query", raw)

    assert isinstance(results, SearchResults)
    assert results.query == "test query"
    assert results.total_results == 2
    assert results.results[0].track_id == "track_1"
    assert results.results[0].vibe_description == "vibe one"
    assert results.results[0].distance == pytest.approx(0.1)
    assert results.results[1].track_id == "track_2"


def test_chroma_query_to_results_normalizes_score_when_distance_is_present() -> None:
    raw: dict[str, list] = {
        "ids": [["t1"]],
        "documents": [["vibe"]],
        "metadatas": [
            [
                {
                    "track_name": "S",
                    "artist_names": "A",
                    "album_name": "Al",
                    "popularity": 50,
                    "spotify_url": "",
                    "genres": "",
                }
            ]
        ],
        "distances": [[0.25]],
    }
    results = chroma_query_to_results("q", raw)

    assert results.has_results
    assert 0.0 <= results.results[0].similarity_score <= 1.0


def test_chroma_query_to_results_clamps_score_when_cosine_distance_is_at_bounds(
    cosine_distance_case: tuple[float, float, float],
) -> None:
    raw_distance, expected_distance, expected_score = cosine_distance_case
    raw: dict[str, list] = {
        "ids": [["t1"]],
        "documents": [["vibe"]],
        "metadatas": [
            [
                {
                    "track_name": "S",
                    "artist_names": "A",
                    "album_name": "Al",
                    "popularity": 50,
                    "spotify_url": "",
                    "genres": "",
                }
            ]
        ],
        "distances": [[raw_distance]],
    }

    results = chroma_query_to_results("q", raw)

    assert results.has_results
    mapped = results.results[0]
    assert mapped.distance == pytest.approx(expected_distance)
    assert mapped.similarity_score == pytest.approx(expected_score)
    assert 0.0 <= mapped.similarity_score <= 1.0
    assert 0.0 <= mapped.similarity_score * 100 <= 100.0


def test_chroma_query_to_results_returns_no_matches_when_rows_are_empty() -> None:
    raw: dict[str, list] = {
        "ids": [[]],
        "documents": [[]],
        "metadatas": [[]],
        "distances": [[]],
    }

    results = chroma_query_to_results("empty query", raw)

    assert results.total_results == 0
    assert not results.has_results


def test_chroma_get_to_indexed_tracks_maps_tracks_when_rows_are_present() -> None:
    raw: dict[str, list] = {
        "ids": ["track_1"],
        "documents": ["vibe description here"],
        "metadatas": [
            {
                "track_name": "Song",
                "artist_names": "Artist",
                "album_name": "Album",
                "popularity": 70,
                "spotify_url": "https://spotify.com/t",
            },
        ],
    }

    tracks = chroma_get_to_indexed_tracks(raw)

    assert len(tracks) == 1
    assert isinstance(tracks[0], IndexedTrack)
    assert tracks[0].id == "track_1"
    assert tracks[0].track_name == "Song"
    assert tracks[0].vibe_description == "vibe description here"
    assert tracks[0].popularity == 70


def test_chroma_get_to_indexed_tracks_returns_empty_list_when_rows_are_empty() -> None:
    raw: dict[str, list] = {"ids": [], "metadatas": [], "documents": []}

    tracks = chroma_get_to_indexed_tracks(raw)

    assert tracks == []
