"""Pydantic schemas for Sync."""
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel


class SyncStatusResponse(BaseModel):
    pending_count: int
    failed_count: int
    last_synced_at: Optional[datetime]
    is_online: bool


class SyncPushResponse(BaseModel):
    pushed: int
    failed: int
    message: str
