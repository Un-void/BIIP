"""Fused screening result."""
from typing import Optional
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON


class ScreeningResult(SQLModel, table=True):
    __tablename__ = "screening_results"

    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: int = Field(foreign_key="screening_sessions.id", unique=True, index=True)

    # Final recommendation
    recommendation: str = Field(max_length=30)
    # LOW_CONCERN | SECONDARY_INSPECTION | HIGH_CONCERN | INSUFFICIENT_EVIDENCE

    overall_score: float = Field(default=0.0)
    confidence: float = Field(default=0.0)

    # Summary of evidence
    evidence_summary: Optional[dict] = Field(default=None, sa_column=Column(JSON))

    # Identity graph snapshot
    identity_graph: Optional[dict] = Field(default=None, sa_column=Column(JSON))

    # Key flags
    has_tamper_flags: bool = Field(default=False)
    has_biometric_mismatch: bool = Field(default=False)
    has_watchlist_hit: bool = Field(default=False)
    has_doc_inconsistency: bool = Field(default=False)
    freshness_degraded: bool = Field(default=False)

    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
