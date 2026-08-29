"""Pydantic schemas for Officer / Auth."""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel


class OfficerLogin(BaseModel):
    badge_number: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    officer_id: int
    badge_number: str
    full_name: str
    is_supervisor: bool


class OfficerCreate(BaseModel):
    badge_number: str
    full_name: str
    rank: str
    station: str
    password: str
    is_supervisor: bool = False


class OfficerRead(BaseModel):
    id: int
    badge_number: str
    full_name: str
    rank: str
    station: str
    is_active: bool
    is_supervisor: bool
    created_at: datetime
    last_login: Optional[datetime]

    model_config = {"from_attributes": True}
