"""Pydantic schemas for Documents."""
from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel


class DocumentRead(BaseModel):
    id: int
    session_id: int
    doc_type: str
    image_path: Optional[str]
    extracted_fields: Optional[Dict[str, Any]]
    mrz_data: Optional[Dict[str, Any]]
    barcode_data: Optional[Dict[str, Any]]
    ocr_confidence: Optional[float]
    validation_passed: Optional[bool]
    validation_issues: Optional[Dict[str, Any]]
    tamper_flags: Optional[Dict[str, Any]]
    ocr_status: str
    validation_status: str
    tamper_status: str
    captured_at: datetime
    processed_at: Optional[datetime]

    model_config = {"from_attributes": True}


class DocumentUploadResponse(BaseModel):
    document_id: int
    session_id: int
    doc_type: str
    message: str


class DocumentProcessResponse(BaseModel):
    document_id: int
    ocr_status: str
    validation_status: str
    tamper_status: str
    extracted_fields: Optional[Dict[str, Any]]
    mrz_data: Optional[Dict[str, Any]]
    validation_issues: Optional[Dict[str, Any]]
    tamper_flags: Optional[Dict[str, Any]]
    ocr_confidence: Optional[float]
