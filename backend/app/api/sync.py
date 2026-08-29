"""Sync router — offline sync queue status and push."""
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select, func

from app.core.database import get_session
from app.core.security import decode_token
from app.models.officer import Officer
from app.models.sync_queue import SyncQueueItem
from app.schemas.sync import SyncStatusResponse, SyncPushResponse
from app.services.sync.sync_service import SyncService

router = APIRouter()
sync_service = SyncService()


async def _get_officer(authorization: str, db: AsyncSession) -> Officer:
    token = (authorization or "").replace("Bearer ", "")
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Unauthorized")
    result = await db.execute(select(Officer).where(Officer.badge_number == payload.get("sub")))
    officer = result.scalar_one_or_none()
    if not officer:
        raise HTTPException(status_code=401, detail="Officer not found")
    return officer


@router.get("/status", response_model=SyncStatusResponse)
async def sync_status(
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_session),
):
    await _get_officer(authorization, db)

    pending = await db.execute(select(func.count(SyncQueueItem.id)).where(SyncQueueItem.status == "PENDING"))
    failed = await db.execute(select(func.count(SyncQueueItem.id)).where(SyncQueueItem.status == "FAILED"))
    last_synced = await db.execute(
        select(SyncQueueItem.synced_at).where(SyncQueueItem.status == "SYNCED")
        .order_by(SyncQueueItem.synced_at.desc()).limit(1)
    )

    is_online = await sync_service.check_connectivity()
    return SyncStatusResponse(
        pending_count=pending.scalar() or 0,
        failed_count=failed.scalar() or 0,
        last_synced_at=last_synced.scalar_one_or_none(),
        is_online=is_online,
    )


@router.post("/push", response_model=SyncPushResponse)
async def push_sync(
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_session),
):
    await _get_officer(authorization, db)
    result = await sync_service.push_pending(db)
    return SyncPushResponse(**result)
