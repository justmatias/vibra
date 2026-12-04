"""
Spotify RAG - Semantic Vibe Searcher
A beautiful Streamlit UI for Spotify authentication and music discovery.
"""

import asyncio

import streamlit as st

from vibra.domain import OAuthToken
from vibra.injections import container
from vibra.utils import Settings

from .components import (
    render_features,
    render_footer,
    render_hero_section,
    render_library_section,
    render_login_button,
    render_search_section,
    render_sidebar,
    render_sync_library_section,
)
from .config import (
    configure_page,
    initialize_session_state,
    inject_custom_css,
)


def start_session(token: OAuthToken) -> None:
    """Store the token and the Spotify user it belongs to in the session."""
    st.session_state.authenticated = True
    st.session_state.access_token = token.access_token
    client = container.infrastructure.spotify_client(access_token=token.access_token)
    st.session_state.user = asyncio.run(client.current_user())


def authenticate_with_code(code: str) -> None:
    """Authenticate with Spotify using the authorization code."""
    with st.spinner("🔐 Authenticating with Spotify..."):
        auth_manager = container.infrastructure.spotify_auth_manager()
        token = asyncio.run(auth_manager.exchange_code(code))
        if token:
            start_session(token)
            st.query_params.clear()
            st.rerun()
        else:
            st.error("❌ Authentication failed. Please try again.")


def restore_cached_session() -> None:
    """Start a session from the cached token, if there is one."""
    auth_manager = container.infrastructure.spotify_auth_manager()
    token = asyncio.run(auth_manager.cached_token())
    if token:
        start_session(token)


def render_authenticated_view() -> None:
    """Render the authenticated dashboard — full width."""
    # ── Search (always visible, on top) ────────────────────
    render_search_section()

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    # ── Sync ────────────────────────────────────────────────
    st.markdown("#### 📥 Sync Library")

    render_sync_library_section(
        access_token=st.session_state.access_token,
    )

    # ── Library / Knowledge Base ────────────────────────────
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    render_library_section()


def render_unauthenticated_view() -> None:
    """Render the view for unauthenticated users."""
    auth_manager = container.infrastructure.spotify_auth_manager()
    render_hero_section()
    auth_url = auth_manager.get_auth_url()
    render_login_button(auth_url)
    render_features()


def app() -> None:
    """Main application entry point."""
    configure_page()
    inject_custom_css()
    initialize_session_state()

    try:
        Settings.CACHE_PATH.mkdir(parents=True, exist_ok=True)
    except Exception as e:  # noqa: BLE001
        render_sidebar()
        render_hero_section()
        st.error(f"⚠️ Configuration Error: {e!s}")
        st.info(
            """
            **Setup Required:**
            1. Copy `.env.sample` to `.env`
            2. Add your Spotify API credentials
            3. Restart the application
            """
        )
        render_features()
        return

    code = st.query_params.get("code")
    if code and not st.session_state.authenticated:
        authenticate_with_code(code)

    if not st.session_state.authenticated:
        restore_cached_session()

    # Render sidebar (pass user if authenticated)
    user = st.session_state.user if st.session_state.authenticated else None
    render_sidebar(user)

    # Main content
    if st.session_state.authenticated and user:
        render_authenticated_view()
    else:
        render_unauthenticated_view()

    render_footer()
