"""Documents router — upload, OCR, validate, tamper-check."""
import os
import uuid
import shutil
from fastapi import APIRouter, Depends, HTTPException, Header, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from datetime import datetime, timezone

from app.core.database import get_session
from app.core.security import decode_token
from app.core.config import settings
from app.models.officer import Officer
from app.models.document import Document
from app.models.audit_log import AuditLog
from app.schemas.document import DocumentRead, DocumentUploadResponse, DocumentProcessResponse
from app.services.ocr.extractor import OCRExtractor
from app.services.ocr.mrz_parser import MRZParser
from app.services.document.validator import DocumentValidator
from app.services.document.identifier import DocumentIdentifier
from app.services.tamper.analyzer import TamperAnalyzer

router = APIRouter()
UPLOAD_DIR = "./uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

ocr = OCRExtractor()
mrz = MRZParser()
validator = DocumentValidator()
identifier = DocumentIdentifier()
tamper = TamperAnalyzer()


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


@router.post("/upload", response_model=DocumentUploadResponse, status_code=201)
async def upload_document(
    session_id: int = Form(...),
    doc_type: str = Form(...),
    file: UploadFile = File(...),
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_session),
):
    await _get_officer(authorization, db)

    # Validate file type
    if file.content_type not in settings.ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail=f"Invalid file type: {file.content_type}")

    # Save image
    ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    filename = f"{uuid.uuid4()}.{ext}"
    path = os.path.join(UPLOAD_DIR, filename)
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    doc = Document(
        session_id=session_id,
        doc_type=doc_type.upper(),
        image_path=path,
        ocr_status="PENDING",
        validation_status="PENDING",
        tamper_status="PENDING",
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    return DocumentUploadResponse(document_id=doc.id, session_id=session_id,
                                  doc_type=doc.doc_type, message="Document uploaded. Call /process to run intelligence pipeline.")


@router.post("/{doc_id}/process", response_model=DocumentProcessResponse)
async def process_document(
    doc_id: int,
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_session),
):
    await _get_officer(authorization, db)
    result = await db.execute(select(Document).where(Document.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    image_path = doc.image_path

    # 1. OCR extraction
    ocr_result = ocr.extract(image_path, doc.doc_type)
    doc.extracted_fields = ocr_result.get("fields", {})
    doc.ocr_confidence = ocr_result.get("confidence", 0.0)
    doc.ocr_status = "DONE"

    # 2. MRZ parsing
    mrz_result = mrz.parse(image_path)
    doc.mrz_data = mrz_result

    # 3. Document type auto-detection if UNKNOWN
    if doc.doc_type == "UNKNOWN":
        doc.doc_type = identifier.identify(ocr_result.get("fields", {}))

    # 4. Validation
    val_result = validator.validate(doc.doc_type, doc.extracted_fields or {}, doc.mrz_data or {})
    doc.validation_passed = val_result.get("passed", False)
    doc.validation_issues = val_result.get("issues", {})
    doc.validation_status = "DONE"

    # 5. Tamper analysis
    tamper_result = tamper.analyze(image_path, doc.extracted_fields or {}, doc.mrz_data or {})
    doc.tamper_flags = tamper_result
    doc.tamper_status = "DONE"
    doc.processed_at = datetime.now(timezone.utc)

    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    return DocumentProcessResponse(
        document_id=doc.id,
        ocr_status=doc.ocr_status,
        validation_status=doc.validation_status,
        tamper_status=doc.tamper_status,
        extracted_fields=doc.extracted_fields,
        mrz_data=doc.mrz_data,
        validation_issues=doc.validation_issues,
        tamper_flags=doc.tamper_flags,
        ocr_confidence=doc.ocr_confidence,
    )


@router.get("/session/{session_id}", response_model=list[DocumentRead])
async def list_session_documents(
    session_id: int,
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_session),
):
    await _get_officer(authorization, db)
    result = await db.execute(select(Document).where(Document.session_id == session_id))
    return result.scalars().all()
