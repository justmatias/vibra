from pydantic import BaseModel, ConfigDict

from vibra.domain import IndexedTrack, VectorStore


class LibraryService(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    store: VectorStore

    async def count(self) -> int:
        return await self.store.count()

    async def list_tracks(self) -> list[IndexedTrack]:
        return await self.store.list_all()

    async def clear(self) -> int:
        """Delete every indexed track and return how many were deleted."""
        track_ids = [track.id for track in await self.store.list_all()]
        if track_ids:
            await self.store.delete(track_ids)
        return len(track_ids)
