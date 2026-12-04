import pytest

from vibra.utils import LogLevel


@pytest.fixture(
    params=[
        LogLevel.INFO,
        LogLevel.WARNING,
        LogLevel.ERROR,
        LogLevel.CRITICAL,
    ]
)
def log_level(request: pytest.FixtureRequest) -> LogLevel:
    return request.param  # type: ignore[no-any-return]


@pytest.fixture
def message() -> str:
    return "Test message"
