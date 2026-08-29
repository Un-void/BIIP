"""Pydantic schemas for Biometrics."""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel


class FaceCaptureResponse(BaseModel):
    capture_id: str
    session_id: int
    quality_score: float
    quality_passed: bool
    quality_issues: List[str]
    liveness_score: Optional[float]
    liveness_passed: Optional[bool]
    face_detected: bool
    message: str


class FaceVerificationResult(BaseModel):
    session_id: int
    similarity_score: float
    match: bool
    threshold_used: float
    confidence: str   # HIGH | MEDIUM | LOW
    compared_documents: List[str]
    liveness_confirmed: bool
