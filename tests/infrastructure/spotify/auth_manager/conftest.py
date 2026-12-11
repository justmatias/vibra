from collections.abc import Generator
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from spotipy.oauth2 import SpotifyOauthError

from vibra.infrastructure import SpotifyAuthManager
from vibra.utils import Settings

VALID_TOKEN_DICT = {
    "access_token": "123",
    "refresh_token": "refresh_123",
    "expires_at": 9999999999.0,
    "scope": "user-library-read",
    "token_type": "Bearer",
}

REFRESHED_TOKEN_DICT = {
    "access_token": "new_123",
    "refresh_token": "new_refresh_123",
    "expires_at": 9999999999.0,
    "scope": "user-library-read",
    "token_type": "Bearer",
}

CACHED_TOKEN_DICT = {
    "access_token": "cached",
    "refresh_token": "cached_refresh",
    "expires_at": 9999999999.0,
    "scope": "user-library-read",
    "token_type": "Bearer",
}


@pytest.fixture(autouse=True)
def _use_temporary_data_directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Settings, "DATA_DIR", tmp_path)


@pytest.fixture
def spotify_cache_path(
    _use_temporary_data_directory: None,  # pylint: disable=unused-argument  # Settings must point at tmp_path first
) -> Path:
    return Settings.CACHE_PATH / ".spotify_cache"


@pytest.fixture
def _write_spotify_cache(spotify_cache_path: Path) -> None:
    spotify_cache_path.parent.mkdir(parents=True)
    spotify_cache_path.write_text("{}", encoding="utf-8")


@pytest.fixture
def mock_spotify_oauth() -> Generator[MagicMock, None, None]:
    with patch("vibra.infrastructure.spotify.auth_manager.SpotifyOAuth") as mock_cls:
        yield mock_cls


@pytest.fixture
def mock_oauth_instance(mock_spotify_oauth: MagicMock) -> MagicMock:
    return mock_spotify_oauth.return_value  # type: ignore[no-any-return]


@pytest.fixture
def auth_manager(mock_oauth_instance: MagicMock) -> SpotifyAuthManager:
    auth_manager = SpotifyAuthManager()
    auth_manager.__dict__["oauth"] = mock_oauth_instance
    return auth_manager


@pytest.fixture
def setup_get_auth_url(mock_oauth_instance: MagicMock) -> None:
    mock_oauth_instance.get_authorize_url.return_value = "http://auth.url"


@pytest.fixture
def setup_exchange_code_success(mock_oauth_instance: MagicMock) -> None:
    mock_oauth_instance.get_access_token.return_value = VALID_TOKEN_DICT


@pytest.fixture
def setup_exchange_code_failure(mock_oauth_instance: MagicMock) -> None:
    mock_oauth_instance.get_access_token.side_effect = SpotifyOauthError("Error")


@pytest.fixture
def setup_refresh_success(mock_oauth_instance: MagicMock) -> None:
    mock_oauth_instance.refresh_access_token.return_value = REFRESHED_TOKEN_DICT


@pytest.fixture
def setup_refresh_failure(mock_oauth_instance: MagicMock) -> None:
    mock_oauth_instance.refresh_access_token.side_effect = SpotifyOauthError("Error")


@pytest.fixture
def setup_cached_token_missing(mock_oauth_instance: MagicMock) -> None:
    mock_oauth_instance.cache_handler.get_cached_token.return_value = None


@pytest.fixture
def setup_cached_token_valid(mock_oauth_instance: MagicMock) -> None:
    mock_oauth_instance.cache_handler.get_cached_token.return_value = CACHED_TOKEN_DICT
    mock_oauth_instance.validate_token.return_value = CACHED_TOKEN_DICT
