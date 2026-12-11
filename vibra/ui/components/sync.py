import asyncio
from collections.abc import AsyncIterator

import streamlit as st

from vibra.domain import EnrichedTrack, SyncProgress
from vibra.injections import container


def render_sync_library_section(access_token: str) -> None:
    """Render the sync library section with inline slider and button.

    Args:
        access_token: Spotify access token for authentication.
    """
    col_slider, col_btn = st.columns([3, 1])
    with col_slider:
        track_limit = st.slider(
            "Songs to analyze",
            min_value=5,
            max_value=100,
            value=20,
            step=5,
            label_visibility="collapsed",
        )
    with col_btn:
        sync_clicked = st.button("📥 Sync Library")

    secs = track_limit * 2
    mins, rem = divmod(secs, 60)
    time_str = f"~{mins} min {rem} sec" if mins else f"~{rem} sec"
    st.caption(f"⚠️ Estimated time: {time_str} (~2 sec per song).")

    if not sync_clicked:
        if st.session_state.get("last_sync_tracks"):
            _render_sync_summary(st.container(), st.session_state.last_sync_tracks)
        return

    spotify_client = container.infrastructure.spotify_client(access_token=access_token)
    sync_service = container.services.library_sync_service(
        track_fetch__music_library=spotify_client,
    )
    st.session_state.last_sync_tracks = asyncio.run(
        _collect_synced_tracks(sync_service.sync_library(limit=track_limit))
    )
    st.rerun()


async def _collect_synced_tracks(
    sync_events: AsyncIterator[SyncProgress | EnrichedTrack],
) -> list[EnrichedTrack]:
    progress_bar = st.progress(0)
    status_container = st.empty()
    tracks: list[EnrichedTrack] = []
    async for item in sync_events:
        if isinstance(item, SyncProgress):
            progress_bar.progress(item.current / item.total)
            status_container.markdown(
                f"""
                <div class="track-card" style="margin: 0;">
                    <div class="track-number">{item.current}/{item.total}</div>
                    <div class="track-info">
                        <div class="track-name">{item.song_title}</div>
                        <div class="track-artist">{item.artist_name}</div>
                    </div>
                    <div class="track-badge lyrics">Processing…</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            tracks.append(item)
    return tracks


def _render_sync_summary(
    summary_container: st.delta_generator.DeltaGenerator,
    enriched_tracks: list[EnrichedTrack],
) -> None:
    """Render the sync summary with metrics and styled track list.

    Args:
        summary_container: Streamlit container to render into.
        enriched_tracks: List of enriched tracks to display.
    """
    with summary_container:
        tracks_with_lyrics = sum(1 for t in enriched_tracks if t.has_lyrics)
        tracks_with_vibes = sum(1 for t in enriched_tracks if t.vibe_description)
        total = len(enriched_tracks)

        # Stats row
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("🎵 Total Synced", total)
        with col2:
            st.metric("📝 With Lyrics", f"{tracks_with_lyrics}/{total}")
        with col3:
            st.metric("🎭 With Vibes", f"{tracks_with_vibes}/{total}")

        # Track list
        with st.expander(
            f"🎵 View Synced Tracks ({min(10, total)} shown)", expanded=True
        ):
            for i, enriched in enumerate(enriched_tracks[:10], start=1):
                track = enriched.track.track

                # Build badge HTML
                if enriched.has_lyrics:
                    badge = f'<span class="track-badge lyrics">✅ Lyrics ({len(enriched.lyrics)} chars)</span>'
                else:
                    badge = '<span class="track-badge no-lyrics">❌ No lyrics</span>'

                st.markdown(
                    f"""
                    <div class="track-card">
                        <div class="track-number">{i}</div>
                        <div class="track-info">
                            <div class="track-name">{track.name}</div>
                            <div class="track-artist">{track.artist_names}</div>
                        </div>
                        {badge}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                if enriched.vibe_description:
                    st.markdown(
                        f"""
                        <div class="result-vibe" style="margin: 0 0 0.5rem 2.5rem;">
                            🎭 {enriched.vibe_description}
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
