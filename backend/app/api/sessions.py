"""Sessions router — create and manage screening sessions."""
import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from datetime import datetime, timezone

from app.core.database import get_session
from app.core.security import decode_token
from app.models.officer import Officer
from app.models.screening_session import ScreeningSession
from app.models.audit_log import AuditLog
from app.schemas.screening import SessionCreate, SessionRead, SessionClose, SessionListResponse

router = APIRouter()


async def _get_officer(authorization: str, db: AsyncSession) -> Officer:
    token = authorization.replace("Bearer ", "") if authorization else ""
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Unauthorized")
    result = await db.execute(select(Officer).where(Officer.badge_number == payload.get("sub")))
    officer = result.scalar_one_or_none()
    if not officer:
        raise HTTPException(status_code=401, detail="Officer not found")
    return officer


@router.post("/", response_model=SessionRead, status_code=201)
async def create_session(
    payload: SessionCreate,
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_session),
):
    officer = await _get_officer(authorization, db)
    session = ScreeningSession(
        session_uuid=str(uuid.uuid4()),
        officer_id=officer.id,
        station=payload.station,
        lane=payload.lane,
        status="OPEN",
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)

    audit = AuditLog(session_id=session.id, officer_id=officer.id, event_type="SESSION_CREATED",
                     event_data={"station": payload.station, "lane": payload.lane})
    db.add(audit)
    await db.commit()
    return session


@router.get("/", response_model=SessionListResponse)
async def list_sessions(
    status: Optional[str] = None,
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_session),
):
    officer = await _get_officer(authorization, db)
    query = select(ScreeningSession).where(ScreeningSession.officer_id == officer.id)
    if status:
        query = query.where(ScreeningSession.status == status)
    query = query.order_by(ScreeningSession.started_at.desc())
    result = await db.execute(query)
    sessions = result.scalars().all()
    return SessionListResponse(total=len(sessions), sessions=sessions)


@router.get("/{session_id}", response_model=SessionRead)
async def get_session_detail(
    session_id: int,
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_session),
):
    await _get_officer(authorization, db)
    result = await db.execute(select(ScreeningSession).where(ScreeningSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.post("/{session_id}/close", response_model=SessionRead)
async def close_session(
    session_id: int,
    payload: SessionClose,
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_session),
):
    officer = await _get_officer(authorization, db)
    result = await db.execute(select(ScreeningSession).where(ScreeningSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session.status = "CLOSED"
    session.completed_at = datetime.now(timezone.utc)
    session.officer_decision = payload.officer_decision
    session.officer_notes = payload.officer_notes
    db.add(session)

    audit = AuditLog(session_id=session_id, officer_id=officer.id, event_type="OFFICER_DECISION",
                     event_data={"decision": payload.officer_decision, "notes": payload.officer_notes})
    db.add(audit)
    await db.commit()
    await db.refresh(session)
    return session
