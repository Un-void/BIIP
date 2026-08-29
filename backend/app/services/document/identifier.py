"""Document type identifier."""
from typing import Dict, Any


class DocumentIdentifier:
    def identify(self, fields: Dict[str, Any]) -> str:
        text = " ".join(str(v) for v in fields.values()).upper()
        if "PASSPORT" in text or "P<" in text:
            return "PASSPORT"
        if "VISA" in text or "TOURIST" in text or "BUSINESS VISA" in text:
            return "VISA"
        if "DRIVING" in text or "LICENCE" in text or "LMV" in text:
            return "DRIVING_LICENCE"
        if "AADHAAR" in text or "VOTER" in text or "PAN" in text:
            return "NATIONAL_ID"
        if "PERMIT" in text or "WORK PERMIT" in text:
            return "PERMIT"
        return "UNKNOWN"
