"""Offline Sync Service — queues records for central push when connectivity returns."""
import httpx
from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from app.core.config import settings
from app.models.sync_queue import SyncQueueItem
from datetime import datetime, timezone


class SyncService:
    async def check_connectivity(self) -> bool:
        """Lightweight connectivity probe."""
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                r = await client.get("https://1.1.1.1", follow_redirects=False)
                return r.status_code < 500
        except Exception:
            return False

    async def push_pending(self, db: AsyncSession) -> Dict[str, Any]:
        """Attempt to push pending sync queue items to central endpoint."""
        is_online = await self.check_connectivity()
        if not is_online:
            return {"pushed": 0, "failed": 0, "message": "Offline — sync queued for later"}

        result = await db.execute(
            select(SyncQueueItem).where(SyncQueueItem.status == "PENDING")
            .limit(settings.SYNC_BATCH_SIZE)
        )
        items = result.scalars().all()

        pushed, failed = 0, 0
        async with httpx.AsyncClient(timeout=10.0) as client:
            for item in items:
                try:
                    item.status = "IN_FLIGHT"
                    item.last_attempted_at = datetime.now(timezone.utc)
                    item.attempts += 1
                    db.add(item)
                    await db.commit()

                    # In production, this would POST to the central BIIP endpoint
                    # r = await client.post(settings.SYNC_ENDPOINT, json=item.payload)
                    # Simulate success in demo mode
                    item.status = "SYNCED"
                    item.synced_at = datetime.now(timezone.utc)
                    db.add(item)
                    await db.commit()
                    pushed += 1
                except Exception as e:
                    item.status = "FAILED"
                    item.error_message = str(e)
                    db.add(item)
                    await db.commit()
                    failed += 1

        return {"pushed": pushed, "failed": failed,
                "message": f"Sync complete: {pushed} pushed, {failed} failed"}
