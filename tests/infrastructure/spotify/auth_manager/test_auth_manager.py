import asyncio
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from vibra.domain import OAuthToken
from vibra.infrastructure import SpotifyAuthManager


@pytest.mark.usefixtures("setup_get_auth_url")
def test_get_auth_url_returns_authorize_url_when_oauth_provides_it(
    auth_manager: SpotifyAuthManager,
    mock_oauth_instance: MagicMock,
) -> None:
    url = auth_manager.get_auth_url()

    assert url == "http://auth.url"
    mock_oauth_instance.get_authorize_url.assert_called_once()


@pytest.mark.asyncio
@pytest.mark.usefixtures("setup_exchange_code_success")
async def test_exchange_code_returns_token_when_spotify_accepts_code(
    auth_manager: SpotifyAuthManager,
    mock_oauth_instance: MagicMock,
) -> None:
    token = await auth_manager.exchange_code("code")
    assert isinstance(token, OAuthToken)
    assert token.access_token == "123"
    mock_oauth_instance.get_access_token.assert_called_with(
        "code", as_dict=True, check_cache=False
    )


@pytest.mark.usefixtures("_write_spotify_cache", "setup_exchange_code_success")
def test_exchange_code_preserves_cached_login_when_cache_exists(
    auth_manager: SpotifyAuthManager,
    spotify_cache_path: Path,
) -> None:
    cached_login = spotify_cache_path.read_text(encoding="utf-8")

    asyncio.run(auth_manager.exchange_code("code"))

    assert spotify_cache_path.read_text(encoding="utf-8") == cached_login


@pytest.mark.asyncio
@pytest.mark.usefixtures("setup_exchange_code_failure")
async def test_exchange_code_returns_none_when_spotify_rejects_code(
    auth_manager: SpotifyAuthManager,
) -> None:
    token = await auth_manager.exchange_code("code_fail")
    assert token is None


@pytest.mark.asyncio
@pytest.mark.usefixtures("setup_refresh_success")
async def test_refresh_returns_new_token_when_spotify_accepts_refresh_token(
    auth_manager: SpotifyAuthManager,
    mock_oauth_instance: MagicMock,
) -> None:
    token = await auth_manager.refresh("refresh_code")
    assert isinstance(token, OAuthToken)
    assert token.access_token == "new_123"
    mock_oauth_instance.refresh_access_token.assert_called_with("refresh_code")


@pytest.mark.asyncio
@pytest.mark.usefixtures("setup_refresh_failure")
async def test_refresh_returns_none_when_spotify_rejects_refresh_token(
    auth_manager: SpotifyAuthManager,
) -> None:
    token = await auth_manager.refresh("refresh_code_fail")
    assert token is None


@pytest.mark.asyncio
@pytest.mark.usefixtures("setup_cached_token_missing")
async def test_cached_token_returns_none_when_cache_is_empty(
    auth_manager: SpotifyAuthManager,
) -> None:
    token = await auth_manager.cached_token()
    assert token is None


@pytest.mark.asyncio
@pytest.mark.usefixtures("setup_cached_token_valid")
async def test_cached_token_returns_token_when_cached_token_is_valid(
    auth_manager: SpotifyAuthManager,
    mock_oauth_instance: MagicMock,
) -> None:
    token = await auth_manager.cached_token()
    assert isinstance(token, OAuthToken)
    assert token.access_token == "cached"
    mock_oauth_instance.validate_token.assert_called_with(
        mock_oauth_instance.cache_handler.get_cached_token.return_value
    )
