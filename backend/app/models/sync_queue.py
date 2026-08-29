"""Offline sync queue — records pending upload when connectivity returns."""
from typing import Optional
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON


class SyncQueueItem(SQLModel, table=True):
    __tablename__ = "sync_queue"

    id: Optional[int] = Field(default=None, primary_key=True)
    record_type: str = Field(max_length=50)
    # SESSION | DOCUMENT | EVIDENCE | RESULT | AUDIT

    record_id: int
    payload: dict = Field(sa_column=Column(JSON))

    status: str = Field(default="PENDING", max_length=20)
    # PENDING | IN_FLIGHT | SYNCED | FAILED

    attempts: int = Field(default=0)
    last_attempted_at: Optional[datetime] = Field(default=None)
    synced_at: Optional[datetime] = Field(default=None)
    error_message: Optional[str] = Field(default=None)

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
