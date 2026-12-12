from collections.abc import AsyncGenerator

from pydantic import BaseModel, ConfigDict

from vibra.domain import SyncProgress, SyncTrackResult, VectorStore
from vibra.utils import LogLevel, log

from .enrichment import EnrichmentService
from .track_fetch import TrackFetchService


class LibrarySyncService(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    track_fetch: TrackFetchService
    enrichment: EnrichmentService
    store: VectorStore

    async def sync_library(
        self, limit: int = 20
    ) -> AsyncGenerator[SyncProgress | SyncTrackResult, None]:
        log(f"Starting library sync (limit={limit})...", LogLevel.INFO)

        tracks = await self.track_fetch.fetch(limit)
        total = len(tracks)
        log(f"Found {total} tracks to process.", LogLevel.INFO)
        indexed_ids = await self.store.existing_ids(
            [saved_track.track_id for saved_track in tracks]
        )

        for i, saved_track in enumerate(tracks, start=1):
            yield SyncProgress(
                current=i,
                total=total,
                song_title=saved_track.track.name,
                artist_name=saved_track.track.artist_names,
            )

            if saved_track.track_id in indexed_ids:
                log(
                    f"Skipping '{saved_track.track.name}' — already indexed.",
                    LogLevel.DEBUG,
                )
                continue

            enriched = await self.enrichment.enrich(saved_track)
            indexed = await self.store.add(enriched)
            if indexed:
                indexed_ids.add(enriched.track_id)
            yield SyncTrackResult(enriched_track=enriched, indexed=indexed)

        log("Library sync completed.", LogLevel.INFO)
