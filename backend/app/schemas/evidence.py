"""Pydantic schemas for Evidence atoms and fusion."""
from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel


class EvidenceAtomRead(BaseModel):
    id: int
    session_id: int
    source: str
    category: str
    finding: str
    detail: Optional[str]
    score_contribution: float
    weight: float
    verdict: str
    payload: Optional[Dict[str, Any]]
    freshness_state: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class EvidenceFusionResult(BaseModel):
    session_id: int
    recommendation: str   # LOW_CONCERN | SECONDARY_INSPECTION | HIGH_CONCERN | INSUFFICIENT_EVIDENCE
    overall_score: float
    confidence: float
    atoms: List[EvidenceAtomRead]
    identity_graph: Optional[Dict[str, Any]]
    flags: Dict[str, bool]
    generated_at: datetime
