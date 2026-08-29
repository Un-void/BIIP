"""Document capture record."""
from typing import Optional
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON


class Document(SQLModel, table=True):
    __tablename__ = "documents"

    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: int = Field(foreign_key="screening_sessions.id", index=True)
    doc_type: str = Field(max_length=50)
    # PASSPORT | VISA | NATIONAL_ID | DRIVING_LICENCE | PERMIT | UNKNOWN

    image_path: Optional[str] = Field(default=None, max_length=500)
    back_image_path: Optional[str] = Field(default=None, max_length=500)

    # Extracted fields as JSON
    extracted_fields: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    mrz_data: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    barcode_data: Optional[dict] = Field(default=None, sa_column=Column(JSON))

    ocr_confidence: Optional[float] = Field(default=None)
    validation_passed: Optional[bool] = Field(default=None)
    validation_issues: Optional[dict] = Field(default=None, sa_column=Column(JSON))
    tamper_flags: Optional[dict] = Field(default=None, sa_column=Column(JSON))

    # Processing status
    ocr_status: str = Field(default="PENDING", max_length=20)
    validation_status: str = Field(default="PENDING", max_length=20)
    tamper_status: str = Field(default="PENDING", max_length=20)

    captured_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    processed_at: Optional[datetime] = Field(default=None)
