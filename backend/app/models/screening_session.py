"""Screening session — one per traveler encounter."""
from typing import Optional
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field


class ScreeningSession(SQLModel, table=True):
    __tablename__ = "screening_sessions"

    id: Optional[int] = Field(default=None, primary_key=True)
    session_uuid: str = Field(unique=True, index=True, max_length=36)
    officer_id: int = Field(foreign_key="officers.id", index=True)
    station: str = Field(max_length=200)
    lane: Optional[str] = Field(default=None, max_length=50)

    # Traveler metadata (de-identified until documents processed)
    traveler_ref: Optional[str] = Field(default=None, max_length=100)

    status: str = Field(default="OPEN", max_length=30)
    # OPEN | DOCUMENTS_CAPTURED | BIOMETRIC_CAPTURED | SCREENING_COMPLETE | CLOSED

    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: Optional[datetime] = Field(default=None)
    officer_decision: Optional[str] = Field(default=None, max_length=50)
    officer_notes: Optional[str] = Field(default=None)
