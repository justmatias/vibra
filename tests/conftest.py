from collections.abc import Generator
from typing import Any

import pytest

from vibra.injections import TestContainer
from vibra.utils import get_logger

pytest_plugins = ["tests.conftest_polyfactory"]


@pytest.fixture
def test_container() -> TestContainer:
    """Fresh TestContainer per test — services share Singleton fakes within it."""
    return TestContainer()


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
        "record_mode": "once",
    }
