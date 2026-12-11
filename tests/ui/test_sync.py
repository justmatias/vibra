import pytest
from streamlit.testing.v1 import AppTest

from vibra.domain import EnrichedTrack, SavedTrack


@pytest.mark.usefixtures("_configure_sync_sessions")
def test_sync_fetches_the_right_tracks_when_sessions_have_different_tokens(
    tracks_by_token: dict[str, SavedTrack],
) -> None:
    app_source = """
import streamlit as st

from vibra.ui.components import render_sync_library_section

render_sync_library_section(st.session_state.access_token)
"""
    for access_token, track in tracks_by_token.items():
        session = AppTest.from_string(app_source, default_timeout=10)
        session.session_state["access_token"] = access_token
        session.run()
        assert "last_sync_tracks" not in session.session_state
        session.button[0].click().run()  # pylint: disable=no-member
        assert not session.exception
        assert session.metric[0].value == "1"  # pylint: disable=no-member
        synced_tracks: list[EnrichedTrack] = session.session_state["last_sync_tracks"]
        assert synced_tracks[0].track.track_id == track.track_id
