import pytest
from dependency_injector import providers
from polyfactory.factories.pydantic_factory import ModelFactory

from vibra.domain import SavedTrack
from vibra.infrastructure import FakeSpotifyClient
from vibra.injections import TestContainer
from vibra.ui.components import sync


@pytest.fixture
def tracks_by_token(
    saved_track_factory: ModelFactory[SavedTrack],
) -> dict[str, SavedTrack]:
    return {
        "first-session": saved_track_factory.build(),
        "second-session": saved_track_factory.build(),
    }


@pytest.fixture
def _configure_sync_sessions(
    *,
    monkeypatch: pytest.MonkeyPatch,
    test_container: TestContainer,
    tracks_by_token: dict[str, SavedTrack],
) -> None:
    def create_spotify_client(*, access_token: str) -> FakeSpotifyClient:
        return FakeSpotifyClient(tracks=[tracks_by_token[access_token]])

    test_container.infrastructure.spotify_client.override(
        providers.Factory(create_spotify_client)
    )
    monkeypatch.setattr(sync, "container", test_container)
