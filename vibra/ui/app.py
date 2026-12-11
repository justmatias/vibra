import asyncio

import streamlit as st
from spotipy import SpotifyException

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
    clear_session,
    configure_page,
    initialize_session_state,
    inject_custom_css,
)


def start_session(token: OAuthToken) -> bool:
    """Store the token and the Spotify user it belongs to in the session."""
    client = container.infrastructure.spotify_client(access_token=token.access_token)
    try:
        user = asyncio.run(client.current_user())
    except SpotifyException:
        st.error("Could not verify your Spotify login. Please connect again.")
        return False
    if user.id != Settings.VIBRA_SPOTIFY_ACCOUNT_ID:
        st.error(
            "Please connect with the configured Spotify account for this Vibra instance."
        )
        return False
    st.session_state.access_token = token.access_token
    st.session_state.user = user
    return True


def authenticate_with_code(code: str) -> None:
    """Authenticate with Spotify using the authorization code."""
    clear_session()
    with st.spinner("🔐 Authenticating with Spotify..."):
        auth_manager = container.infrastructure.spotify_auth_manager()
        token = asyncio.run(auth_manager.exchange_code(code))
        if token is None:
            st.error("❌ Authentication failed. Please try again.")
        elif start_session(token):
            auth_manager.cache_token(token)
            st.query_params.clear()
            st.rerun()
        del st.query_params["code"]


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
    render_library_section(container.services.library_service())


def render_unauthenticated_view() -> None:
    """Render the view for unauthenticated users."""
    auth_manager = container.infrastructure.spotify_auth_manager()
    render_hero_section()
    auth_url = auth_manager.get_auth_url()
    render_login_button(auth_url)
    render_features()


def app() -> None:
    """Render the Streamlit app for Spotify authentication and vibe search."""
    configure_page()
    inject_custom_css()
    initialize_session_state()

    if not Settings.VIBRA_SPOTIFY_ACCOUNT_ID:
        st.error(
            "Set VIBRA_SPOTIFY_ACCOUNT_ID in .env to your Spotify account ID, then restart Vibra."
        )
        return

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
    if code:
        authenticate_with_code(code)
    elif not st.session_state.user:
        restore_cached_session()

    # Render sidebar (pass user if authenticated)
    user = st.session_state.user
    render_sidebar(user)

    # Main content
    if user:
        render_authenticated_view()
    else:
        render_unauthenticated_view()

    render_footer()
