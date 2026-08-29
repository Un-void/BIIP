"""Evidence atom — a single signed piece of evidence."""
from typing import Optional
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON


class EvidenceAtom(SQLModel, table=True):
    __tablename__ = "evidence_atoms"

    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: int = Field(foreign_key="screening_sessions.id", index=True)

    # Source subsystem
    source: str = Field(max_length=100)
    # e.g. OCR_EXTRACTION | MRZ_VALIDATION | TAMPER_ANALYSIS | FACE_VERIFICATION |
    #       CROSS_DOC_CONSISTENCY | WATCHLIST_CHECK | FRESHNESS | JOURNEY_CHRONOLOGY

    category: str = Field(max_length=50)
    # DOCUMENT | BIOMETRIC | CONSISTENCY | JOURNEY | AUTHORITATIVE

    finding: str = Field(max_length=500)
    detail: Optional[str] = Field(default=None)

    # Score contribution: positive = reduces concern, negative = raises concern
    score_contribution: float = Field(default=0.0)
    weight: float = Field(default=1.0)

    # SUPPORTS_CLEAR | RAISES_CONCERN | NEUTRAL | INSUFFICIENT
    verdict: str = Field(max_length=30)

    # Structured payload
    payload: Optional[dict] = Field(default=None, sa_column=Column(JSON))

    # Freshness state if applicable
    freshness_state: Optional[str] = Field(default=None, max_length=30)
    # VERIFIED_FRESH | VERIFIED_STALE | UNAVAILABLE | CONFIRMED_ADVERSE

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
