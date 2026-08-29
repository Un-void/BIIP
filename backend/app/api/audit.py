"""Audit router — retrieve immutable audit trail."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Header, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.core.database import get_session
from app.core.security import decode_token
from app.models.officer import Officer
from app.models.audit_log import AuditLog

router = APIRouter()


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


@router.get("/session/{session_id}")
async def get_session_audit(
    session_id: int,
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_session),
):
    await _get_officer(authorization, db)
    result = await db.execute(
        select(AuditLog).where(AuditLog.session_id == session_id).order_by(AuditLog.timestamp)
    )
    return result.scalars().all()


@router.get("/officer/{officer_id}")
async def get_officer_audit(
    officer_id: int,
    limit: int = Query(50, le=200),
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_session),
):
    await _get_officer(authorization, db)
    result = await db.execute(
        select(AuditLog).where(AuditLog.officer_id == officer_id)
        .order_by(AuditLog.timestamp.desc()).limit(limit)
    )
    return result.scalars().all()
