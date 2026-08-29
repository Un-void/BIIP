"""Biometrics router — face capture, liveness, verification."""
import os
import uuid
import shutil
from fastapi import APIRouter, Depends, HTTPException, Header, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.core.database import get_session
from app.core.security import decode_token
from app.core.config import settings
from app.models.officer import Officer
from app.models.document import Document
from app.schemas.biometric import FaceCaptureResponse, FaceVerificationResult
from app.services.biometric.face_detector import FaceDetector
from app.services.biometric.face_verifier import FaceVerifier
from app.services.biometric.liveness import LivenessChecker

router = APIRouter()
BIOMETRIC_DIR = "./uploads/biometric"
os.makedirs(BIOMETRIC_DIR, exist_ok=True)

detector = FaceDetector()
verifier = FaceVerifier()
liveness = LivenessChecker()

# In-memory store for live capture embeddings per session (prototype)
_live_captures: dict = {}


async def _get_officer(authorization: str, db: AsyncSession) -> Officer:
    token = (authorization or "").replace("Bearer ", "")
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Unauthorized")
    result = await db.execute(select(Officer).where(Officer.badge_number == payload.get("sub")))
    officer = result.scalar_one_or_none()
    if not officer:
        raise HTTPException(status_code=401, detail="Officer not found")
    return officer


@router.post("/capture", response_model=FaceCaptureResponse)
async def capture_face(
    session_id: int = Form(...),
    file: UploadFile = File(...),
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_session),
):
    await _get_officer(authorization, db)

    ext = (file.filename or "capture.jpg").split(".")[-1]
    filename = f"live_{session_id}_{uuid.uuid4()}.{ext}"
    path = os.path.join(BIOMETRIC_DIR, filename)
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    detect_result = detector.detect_and_assess(path)
    liveness_result = liveness.check(path)

    capture_id = str(uuid.uuid4())
    if detect_result.get("face_detected"):
        _live_captures[session_id] = {
            "path": path,
            "embedding": detect_result.get("embedding"),
            "capture_id": capture_id,
        }

    return FaceCaptureResponse(
        capture_id=capture_id,
        session_id=session_id,
        quality_score=detect_result.get("quality_score", 0.0),
        quality_passed=detect_result.get("quality_passed", False),
        quality_issues=detect_result.get("quality_issues", []),
        liveness_score=liveness_result.get("score"),
        liveness_passed=liveness_result.get("passed"),
        face_detected=detect_result.get("face_detected", False),
        message="Face captured successfully" if detect_result.get("face_detected") else "No face detected",
    )


@router.post("/verify/{session_id}", response_model=FaceVerificationResult)
async def verify_face(
    session_id: int,
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_session),
):
    await _get_officer(authorization, db)

    if session_id not in _live_captures:
        raise HTTPException(status_code=400, detail="No live face capture found for this session. Call /capture first.")

    live = _live_captures[session_id]
    docs = await db.execute(
        select(Document).where(Document.session_id == session_id, Document.doc_type.in_(["PASSPORT", "NATIONAL_ID"]))
    )
    doc_list = docs.scalars().all()

    doc_image_paths = [d.image_path for d in doc_list if d.image_path]
    compared = [d.doc_type for d in doc_list]

    result = verifier.verify(live["path"], doc_image_paths)

    return FaceVerificationResult(
        session_id=session_id,
        similarity_score=result["similarity"],
        match=result["match"],
        threshold_used=result["threshold"],
        confidence=result["confidence"],
        compared_documents=compared,
        liveness_confirmed=_live_captures[session_id].get("liveness_passed", False),
    )
