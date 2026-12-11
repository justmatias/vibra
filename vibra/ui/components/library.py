import asyncio

import pandas as pd
import streamlit as st

from vibra.domain import IndexedTrack
from vibra.services import LibraryService


@st.fragment
def render_library_section(library_service: LibraryService) -> None:
    """Render the library section showing indexed tracks with improved visuals."""
    st.markdown(
        """
        <div class="dashboard-card">
            <div class="dashboard-card-header">
                <span class="dashboard-card-icon">📚</span>
                <h3 class="dashboard-card-title">Knowledge Base</h3>
            </div>
            <p class="dashboard-card-description">
                Browse the tracks indexed in your local vector database — these are searchable by vibe.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    count = asyncio.run(library_service.count())

    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        st.metric("🗄️ Indexed Tracks", count)

    with col2:
        if st.button("🔄 Refresh", key="refresh_library"):
            st.rerun()

    if count == 0:
        _render_empty_library()
        return

    with col3:
        _render_clear_controls(library_service)

    with st.spinner("Loading tracks..."):
        tracks = asyncio.run(library_service.list_tracks())

    if not tracks:
        st.info("No tracks found.")
        return

    _render_tracks_table(tracks)


def _render_clear_controls(library_service: LibraryService) -> None:
    if not st.session_state.get("confirm_clear"):
        if st.button("🗑️ Clear Database", key="clear_library", type="secondary"):
            st.session_state.confirm_clear = True
            st.rerun()
        return

    st.warning("This will delete all indexed tracks. Are you sure?")
    yes_col, no_col = st.columns(2)
    with no_col:
        if st.button("❌ Cancel", key="confirm_clear_no"):
            st.session_state.confirm_clear = False
            st.rerun()
    with yes_col:
        if not st.button("✅ Yes, clear", key="confirm_clear_yes", type="primary"):
            return
        with st.spinner("Clearing database..."):
            deleted = asyncio.run(library_service.clear())
        st.session_state.confirm_clear = False
        st.toast(f"✅ Deleted {deleted} tracks from database!")
        st.rerun()


def _render_tracks_table(tracks: list[IndexedTrack]) -> None:
    rows = [
        {
            "Track": f"{t.spotify_url}#{t.track_name}" if t.spotify_url else t.track_name,
            "Artist": t.artist_names,
            "Album": t.album_name,
            "Vibe": t.vibe_description,
            "Popularity": t.popularity,
        }
        for t in tracks
    ]

    st.dataframe(
        pd.DataFrame(rows),
        column_config={
            "Track": st.column_config.LinkColumn(
                "Track",
                display_text=r".*#(.+)",
            ),
            "Vibe": st.column_config.TextColumn("Vibe Description", width="large"),
            "Popularity": st.column_config.ProgressColumn(
                "Popularity",
                help="Track popularity on Spotify",
                format="%d",
                min_value=0,
                max_value=100,
            ),
        },
        column_order=["Track", "Artist", "Album", "Vibe", "Popularity"],
        use_container_width=True,
        hide_index=True,
    )


def _render_empty_library() -> None:
    st.markdown(
        """
        <div class="empty-state">
            <div class="empty-state-icon">📦</div>
            <div class="empty-state-title">Knowledge base is empty</div>
            <div class="empty-state-text">
                Sync your library above to start indexing tracks for vibe search.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
