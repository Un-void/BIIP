"""Pydantic schemas for Screening sessions."""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel


class SessionCreate(BaseModel):
    station: str
    lane: Optional[str] = None


class SessionRead(BaseModel):
    id: int
    session_uuid: str
    officer_id: int
    station: str
    lane: Optional[str]
    traveler_ref: Optional[str]
    status: str
    started_at: datetime
    completed_at: Optional[datetime]
    officer_decision: Optional[str]
    officer_notes: Optional[str]

    model_config = {"from_attributes": True}


class SessionClose(BaseModel):
    officer_decision: str   # CLEARED | REFERRED | DETAINED | DEFERRED
    officer_notes: Optional[str] = None


class SessionListResponse(BaseModel):
    total: int
    sessions: list[SessionRead]
