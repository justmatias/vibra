import asyncio
import json
from functools import cached_property
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock
from typing import Any

import stamina
from pydantic import BaseModel
from spotipy.cache_handler import CacheHandler, MemoryCacheHandler
from spotipy.oauth2 import CacheFileHandler, SpotifyOAuth, SpotifyOauthError

from vibra.domain import OAuthToken
from vibra.utils import LogLevel, Settings, log

from .config import RETRY_ON
from .mappers import to_token

_cache_lock = Lock()


class SpotifyTokenCache(CacheFileHandler):
    def save_token_to_cache(self, token_info: dict[str, Any]) -> None:
        path = Path(self.cache_path)
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete_on_close=False
        ) as temporary_file:
            json.dump(token_info, temporary_file)
            temporary_file.close()
            Path(temporary_file.name).replace(path)


class SpotifyAuthManager(BaseModel):
    model_config = {"arbitrary_types_allowed": True}

    @cached_property
    def oauth(self) -> SpotifyOAuth:
        return self._create_oauth(SpotifyTokenCache(cache_path=str(self._cache_path)))

    @cached_property
    def _cache_path(self) -> Path:
        return Settings.CACHE_PATH / ".spotify_cache"

    @staticmethod
    def _create_oauth(cache_handler: CacheHandler) -> SpotifyOAuth:
        return SpotifyOAuth(
            client_id=Settings.SPOTIFY_CLIENT_ID,
            client_secret=Settings.SPOTIFY_CLIENT_SECRET,
            redirect_uri=Settings.SPOTIFY_REDIRECT_URI,
            scope=Settings.SPOTIFY_SCOPES,
            cache_handler=cache_handler,
            show_dialog=True,
        )

    def get_auth_url(self) -> str:
        return self.oauth.get_authorize_url()  # type: ignore[no-any-return]

    @stamina.retry(on=RETRY_ON, attempts=3)
    def _exchange_code_sync(self, code: str) -> OAuthToken | None:
        try:
            oauth = self._create_oauth(MemoryCacheHandler())
            token_info = oauth.get_access_token(code, as_dict=True, check_cache=False)
            return to_token(token_info)
        except SpotifyOauthError as e:
            log(f"Failed to get access token: {e}", LogLevel.WARNING)
            return None

    async def exchange_code(self, code: str) -> OAuthToken | None:
        return await asyncio.to_thread(self._exchange_code_sync, code)

    async def cached_token(self) -> OAuthToken | None:
        def _get() -> OAuthToken | None:
            with _cache_lock:
                token_info = self.oauth.cache_handler.get_cached_token()
                if not token_info or "expires_at" not in token_info:
                    return None
                try:
                    token_info = self.oauth.validate_token(token_info)
                except SpotifyOauthError as e:
                    log(f"Failed to restore Spotify login: {e}", LogLevel.WARNING)
                    return None
            if token_info is None:
                return None
            return to_token(token_info)

        return await asyncio.to_thread(_get)

    @stamina.retry(on=RETRY_ON, attempts=3)
    def _refresh_sync(self, refresh_token: str) -> OAuthToken | None:
        try:
            oauth = self._create_oauth(MemoryCacheHandler())
            token_info = oauth.refresh_access_token(refresh_token)
            return to_token(token_info)
        except SpotifyOauthError as e:
            log(f"Failed to refresh token: {e}", LogLevel.WARNING)
            return None

    async def refresh(self, refresh_token: str) -> OAuthToken | None:
        return await asyncio.to_thread(self._refresh_sync, refresh_token)

    def cache_token(self, token: OAuthToken) -> None:
        with _cache_lock:
            self.oauth.cache_handler.save_token_to_cache(token.model_dump())

    def clear_cache(self) -> None:
        with _cache_lock:
            self._cache_path.unlink(missing_ok=True)
