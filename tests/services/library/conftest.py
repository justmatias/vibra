import asyncio

import pytest
from polyfactory.factories.pydantic_factory import ModelFactory

from vibra.domain import EnrichedTrack, SavedTrack
from vibra.infrastructure import VectorDBRepository
from vibra.injections import TestContainer
from vibra.services import LibraryService


@pytest.fixture
def vector_store(test_container: TestContainer) -> VectorDBRepository:
    return test_container.infrastructure.vectordb_repository()  # type: ignore[no-any-return]


@pytest.fixture
def library_service(test_container: TestContainer) -> LibraryService:
    return test_container.services.library_service()  # type: ignore[no-any-return]


@pytest.fixture
def indexed_tracks(
    enriched_track_factory: ModelFactory[EnrichedTrack],
    saved_track_factory: ModelFactory[SavedTrack],
) -> list[EnrichedTrack]:
    return [
        enriched_track_factory.build(
            track=saved_track_factory.build(),
            vibe_description=f"Vibe number {index}",
        )
        for index in range(3)
    ]


@pytest.fixture
def _populate_library(
    vector_store: VectorDBRepository,
    indexed_tracks: list[EnrichedTrack],
) -> None:
    asyncio.run(vector_store.add_many(indexed_tracks))
