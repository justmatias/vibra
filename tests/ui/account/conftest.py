import asyncio
from collections.abc import Callable
from importlib import import_module
from pathlib import Path
from typing import cast

import chromadb
import pytest
from dependency_injector import providers
from polyfactory.factories.pydantic_factory import ModelFactory
from spotipy.oauth2 import SpotifyOAuth
from streamlit.testing.v1 import AppTest

from vibra.domain import EnrichedTrack, SpotifyUser
from vibra.infrastructure import (
    FakeLLMClient,
    SpotifyClient,
    StubEmbeddingFunction,
    VectorDBRepository,
)
from vibra.injections import ProductionContainer
from vibra.ui.components import library, search, sidebar
from vibra.utils import Settings


@pytest.fixture
def _configure_account_login(
    *,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    spotify_user_factory: ModelFactory[SpotifyUser],
) -> None:
    def exchange_code(
        oauth: SpotifyOAuth, code: str, *, as_dict: bool, check_cache: bool = True
    ) -> dict[str, str | int]:
        assert as_dict
        assert not check_cache
        token_info: dict[str, str | int] = {
            "access_token": code,
            "token_type": "Bearer",
            "expires_at": 0,
            "scope": Settings.SPOTIFY_SCOPES,
        }
        oauth.cache_handler.save_token_to_cache(token_info)
        return token_info

    async def current_user(client: SpotifyClient) -> SpotifyUser:
        return spotify_user_factory.build(id=client.access_token)

    monkeypatch.setattr(Settings, "DATA_DIR", tmp_path)
    monkeypatch.setattr(Settings, "VIBRA_SPOTIFY_ACCOUNT_ID", "owner-account")
    monkeypatch.setattr(SpotifyOAuth, "get_access_token", exchange_code)
    monkeypatch.setattr(SpotifyOAuth, "is_token_expired", staticmethod(lambda _: False))
    monkeypatch.setattr(SpotifyClient, "current_user", current_user)


@pytest.fixture
def _configure_owner_app(
    *,
    monkeypatch: pytest.MonkeyPatch,
    owner_container: ProductionContainer,
) -> None:
    for module in (import_module("vibra.ui.app"), library, search, sidebar):
        monkeypatch.setattr(module, "container", owner_container)


@pytest.fixture
def create_account_container(
    _configure_account_login: None,
) -> Callable[[], ProductionContainer]:
    def create() -> ProductionContainer:
        container = ProductionContainer()
        repository = cast(
            providers.Singleton[VectorDBRepository],
            container.infrastructure.vectordb_repository,
        )
        repository.add_kwargs(embedding_fn=StubEmbeddingFunction())
        container.infrastructure.llm_client.override(FakeLLMClient())
        return container

    return create


@pytest.fixture
def owner_container(
    create_account_container: Callable[[], ProductionContainer],
) -> ProductionContainer:
    return create_account_container()


@pytest.fixture
def create_account_session(_configure_owner_app: None) -> Callable[[], AppTest]:
    def create() -> AppTest:
        return AppTest.from_string("from vibra.ui.app import app\napp()")

    return create


@pytest.fixture
def signed_in_owner(create_account_session: Callable[[], AppTest]) -> AppTest:
    account_session = create_account_session()
    account_session.query_params["code"] = "owner-account"
    account_session.run()
    assert not account_session.exception
    assert account_session.session_state["user"].id == "owner-account"
    return account_session


@pytest.fixture
def owner_library(owner_container: ProductionContainer) -> VectorDBRepository:
    return owner_container.infrastructure.vectordb_repository()  # type: ignore[no-any-return]


@pytest.fixture
def other_library(
    *,
    monkeypatch: pytest.MonkeyPatch,
    create_account_container: Callable[[], ProductionContainer],
) -> VectorDBRepository:
    with monkeypatch.context() as other_account:
        other_account.setattr(Settings, "VIBRA_SPOTIFY_ACCOUNT_ID", "other-account")
        container = create_account_container()
        return container.infrastructure.vectordb_repository()  # type: ignore[no-any-return]


@pytest.fixture
def legacy_library(tmp_path: Path) -> VectorDBRepository:
    return VectorDBRepository(
        client=chromadb.PersistentClient(path=str(tmp_path / "chromadb")),
        embedding_fn=StubEmbeddingFunction(),
    )


@pytest.fixture
def _index_tracks(
    *,
    owner_library: VectorDBRepository,
    other_library: VectorDBRepository,
    legacy_library: VectorDBRepository,
    enriched_track_factory: ModelFactory[EnrichedTrack],
) -> None:
    for repository in (owner_library, other_library, legacy_library):
        track = enriched_track_factory.build(vibe_description="Introspective indie")
        asyncio.run(repository.add(track))
