"""Officer / authentication model."""
from typing import Optional
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field


class Officer(SQLModel, table=True):
    __tablename__ = "officers"

    id: Optional[int] = Field(default=None, primary_key=True)
    badge_number: str = Field(unique=True, index=True, max_length=50)
    full_name: str = Field(max_length=200)
    rank: str = Field(max_length=100)
    station: str = Field(max_length=200)
    hashed_password: str
    is_active: bool = Field(default=True)
    is_supervisor: bool = Field(default=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_login: Optional[datetime] = Field(default=None)
