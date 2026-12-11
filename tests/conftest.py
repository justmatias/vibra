import asyncio
from collections.abc import Generator
from typing import Any

import pytest
from polyfactory.factories.pydantic_factory import ModelFactory

from vibra.domain import EnrichedTrack, SavedTrack
from vibra.infrastructure import VectorDBRepository
from vibra.injections import TestContainer
from vibra.services import LibraryService
from vibra.utils import get_logger

pytest_plugins = ["tests.conftest_polyfactory"]


@pytest.fixture
def test_container() -> TestContainer:
    """Fresh TestContainer per test — services share Singleton fakes within it."""
    return TestContainer()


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


@pytest.fixture
def capture_logs() -> Generator[list[str]]:
    logger = get_logger()
    output = []
    handler_id = logger.add(output.append)
    yield output
    logger.remove(handler_id)


@pytest.fixture(scope="module")
def vcr_config() -> dict[str, Any]:
    return {
        "filter_headers": [("Authorization", "Bearer MOCKED_TOKEN")],
        "filter_query_parameters": [("access_token", "MOCKED_TOKEN")],
        "ignore_localhost": False,
    }
