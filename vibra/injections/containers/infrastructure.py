import chromadb
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction
from dependency_injector import containers, providers

from vibra.infrastructure import (
    GeniusClient,
    LLMClient,
    SpotifyAuthManager,
    SpotifyClient,
    VectorDBRepository,
)
from vibra.utils import Settings


class InfrastructureContainer(containers.DeclarativeContainer):
    """Container for production infrastructure layer dependencies."""

    spotify_client = providers.Factory(SpotifyClient)
    spotify_auth_manager = providers.Singleton(SpotifyAuthManager)
    genius_client = providers.Singleton(GeniusClient)
    llm_client = providers.Singleton(LLMClient)

    _chromadb_client = providers.Singleton(
        chromadb.PersistentClient,
        path=providers.Callable(lambda: str(Settings.CHROMADB_PATH)),
    )
    _embedding_fn = providers.Singleton(
        OllamaEmbeddingFunction,
        model_name=Settings.EMBEDDING_MODEL,
    )
    vectordb_repository = providers.Singleton(
        VectorDBRepository,
        client=_chromadb_client,
        embedding_fn=_embedding_fn,
    )
