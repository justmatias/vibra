import asyncio
from functools import cached_property

import stamina
from chromadb import Collection, EmbeddingFunction
from chromadb.api import ClientAPI
from pydantic import BaseModel, ConfigDict

from vibra.domain import EnrichedTrack, IndexedTrack, SearchResults
from vibra.utils import LogLevel, Settings, log

from .config import RETRY_ON
from .mappers import (
    chroma_get_to_indexed_tracks,
    chroma_query_to_results,
    enriched_to_metadata,
)


class VectorDBRepository(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    client: ClientAPI
    embedding_fn: EmbeddingFunction
    collection_name: str = Settings.CHROMADB_COLLECTION

    @cached_property
    def collection(self) -> Collection:
        log(
            f"Initializing ChromaDB collection '{self.collection_name}'",
            LogLevel.INFO,
        )
        return self.client.get_or_create_collection(
            name=self.collection_name,
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"},
        )

    async def existing_ids(self, track_ids: list[str]) -> set[str]:
        if not track_ids:
            return set()
        return set(await asyncio.to_thread(self._get_ids, track_ids))

    async def add(self, track: EnrichedTrack) -> bool:
        return await self.add_many([track])

    async def add_many(self, tracks: list[EnrichedTrack]) -> bool:
        ids: list[str] = []
        documents: list[str] = []
        metadatas: list[dict] = []
        for track in tracks:
            if not track.vibe_description:
                continue
            ids.append(track.track_id)
            documents.append(track.vibe_description)
            metadatas.append(enriched_to_metadata(track))
        if not ids:
            return False
        log(f"Adding {len(ids)} tracks to VectorDB...", LogLevel.INFO)
        await asyncio.to_thread(self._add_to_collection, ids, documents, metadatas)
        return True

    async def search(self, query: str, n_results: int = 10) -> SearchResults:
        log(f"Searching for vibe: '{query}'", LogLevel.INFO)
        raw = await asyncio.to_thread(self._query_collection, query, n_results)
        results = chroma_query_to_results(query, raw)
        log(f"Found {results.total_results} matching tracks", LogLevel.INFO)
        return results

    async def count(self) -> int:
        return await asyncio.to_thread(self.collection.count)

    async def delete(self, ids: list[str]) -> None:
        log(f"Deleting {len(ids)} tracks from VectorDB...", LogLevel.INFO)
        await asyncio.to_thread(self.collection.delete, ids)

    async def list_all(self) -> list[IndexedTrack]:
        log("Retrieving all indexed tracks from VectorDB...", LogLevel.INFO)
        raw = await asyncio.to_thread(self.collection.get)
        return chroma_get_to_indexed_tracks(raw)

    @stamina.retry(on=RETRY_ON, attempts=3)
    def _get_ids(self, track_ids: list[str]) -> list[str]:
        result: dict[str, list] = self.collection.get(ids=track_ids, include=[])
        return result["ids"]

    @stamina.retry(on=RETRY_ON, attempts=3)
    def _add_to_collection(
        self,
        ids: list[str],
        documents: list[str],
        metadatas: list[dict],
    ) -> None:
        self.collection.add(ids=ids, documents=documents, metadatas=metadatas)

    @stamina.retry(on=RETRY_ON, attempts=3)
    def _query_collection(self, query: str, n_results: int) -> dict[str, list]:
        return self.collection.query(query_texts=[query], n_results=n_results)  # type: ignore[no-any-return]
