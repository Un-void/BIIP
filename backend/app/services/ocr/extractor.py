"""
OCR Extractor — extracts structured fields from document images.
Supports: mock (deterministic), tesseract, paddleocr backends.
"""
from typing import Dict, Any
from app.core.config import settings


class OCRExtractor:
    def __init__(self):
        self.backend = settings.OCR_BACKEND
        self._engine = None
        if self.backend == "paddleocr":
            self._init_paddle()
        elif self.backend == "tesseract":
            self._init_tesseract()

    def _init_paddle(self):
        try:
            from paddleocr import PaddleOCR
            self._engine = PaddleOCR(use_angle_cls=True, lang="en", show_log=False)
        except ImportError:
            print("[OCR] PaddleOCR not installed — falling back to mock")
            self.backend = "mock"

    def _init_tesseract(self):
        try:
            import pytesseract
            self._engine = pytesseract
        except ImportError:
            print("[OCR] pytesseract not installed — falling back to mock")
            self.backend = "mock"

    def extract(self, image_path: str, doc_type: str) -> Dict[str, Any]:
        """Extract structured fields from a document image."""
        if self.backend == "paddleocr":
            return self._extract_paddle(image_path, doc_type)
        elif self.backend == "tesseract":
            return self._extract_tesseract(image_path, doc_type)
        else:
            return self._extract_mock(image_path, doc_type)

    def _extract_mock(self, image_path: str, doc_type: str) -> Dict[str, Any]:
        """Deterministic mock extraction for development/demo."""
        mock_fields = {
            "PASSPORT": {
                "surname": "SHARMA",
                "given_names": "RAJESH KUMAR",
                "nationality": "IND",
                "date_of_birth": "1985-06-15",
                "sex": "M",
                "date_of_expiry": "2031-09-20",
                "personal_number": "P1234567",
                "passport_number": "Z1234567",
                "place_of_birth": "NEW DELHI",
                "place_of_issue": "NEW DELHI",
                "date_of_issue": "2021-09-20",
            },
            "VISA": {
                "surname": "SHARMA",
                "given_names": "RAJESH KUMAR",
                "nationality": "IND",
                "date_of_birth": "1985-06-15",
                "visa_number": "V9876543",
                "visa_type": "TOURIST",
                "valid_from": "2025-01-01",
                "valid_until": "2025-12-31",
                "issued_by": "UK VISA CENTRE",
                "entries": "SINGLE",
            },
            "NATIONAL_ID": {
                "surname": "SHARMA",
                "given_names": "RAJESH KUMAR",
                "date_of_birth": "1985-06-15",
                "id_number": "MH1234567890",
                "sex": "M",
                "address": "123 MG ROAD, MUMBAI",
            },
            "DRIVING_LICENCE": {
                "surname": "SHARMA",
                "given_names": "RAJESH KUMAR",
                "date_of_birth": "1985-06-15",
                "licence_number": "MH-0120180098765",
                "valid_until": "2041-06-14",
                "vehicle_classes": "LMV",
            },
        }
        fields = mock_fields.get(doc_type, {"raw_text": f"Mock OCR output for {doc_type}"})
        return {"fields": fields, "confidence": 0.92, "backend": "mock"}

    def _extract_paddle(self, image_path: str, doc_type: str) -> Dict[str, Any]:
        result = self._engine.ocr(image_path, cls=True)
        raw_lines = []
        for line_group in (result or []):
            for item in (line_group or []):
                if item and len(item) >= 2:
                    raw_lines.append({"text": item[1][0], "confidence": item[1][1]})
        return {"fields": {"raw_lines": raw_lines}, "confidence": 0.85, "backend": "paddleocr"}

    def _extract_tesseract(self, image_path: str, doc_type: str) -> Dict[str, Any]:
        import cv2
        img = cv2.imread(image_path)
        text = self._engine.image_to_string(img)
        return {"fields": {"raw_text": text}, "confidence": 0.75, "backend": "tesseract"}
