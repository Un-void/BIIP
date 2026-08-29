"""Immutable audit log."""
from typing import Optional
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON


class AuditLog(SQLModel, table=True):
    __tablename__ = "audit_logs"

    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: Optional[int] = Field(default=None, foreign_key="screening_sessions.id", index=True)
    officer_id: Optional[int] = Field(default=None, foreign_key="officers.id", index=True)

    event_type: str = Field(max_length=100)
    # SESSION_CREATED | DOCUMENT_CAPTURED | OCR_COMPLETE | BIOMETRIC_CAPTURED |
    # SCREENING_COMPLETE | OFFICER_DECISION | SYNC_PUSH | SYSTEM_ERROR | ...

    event_data: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    ip_address: Optional[str] = Field(default=None, max_length=45)
    user_agent: Optional[str] = Field(default=None, max_length=500)

    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), index=True)
