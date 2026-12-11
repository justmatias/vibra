import pytest
from dependency_injector import providers
from polyfactory.factories.pydantic_factory import ModelFactory
from streamlit.testing.v1 import AppTest

from vibra.domain import SavedTrack
from vibra.infrastructure import FakeSpotifyClient
from vibra.injections import TestContainer
from vibra.services import LibraryService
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


LIBRARY_APP_SOURCE = """
import streamlit as st

from vibra.ui.components import render_library_section

render_library_section(st.session_state.library_service)
"""


@pytest.fixture
def library_session(
    library_service: LibraryService,
    _populate_library: None,  # pylint: disable=unused-argument  # The store must be filled before the first render
) -> AppTest:
    session = AppTest.from_string(LIBRARY_APP_SOURCE, default_timeout=10)
    session.session_state["library_service"] = library_service
    return session.run()
