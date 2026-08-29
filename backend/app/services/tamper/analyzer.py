"""Tamper Analyzer — cross-field consistency + image tamper heuristics."""
from typing import Dict, Any, List
import os


class TamperAnalyzer:
    def analyze(self, image_path: str, fields: Dict[str, Any], mrz: Dict[str, Any]) -> Dict[str, Any]:
        flags = []
        risk_level = "NONE"

        # 1. Cross-field consistency checks
        flags += self._cross_field_checks(fields, mrz)

        # 2. Image-level heuristics (mock or real)
        flags += self._image_heuristics(image_path)

        if any(f["severity"] == "HIGH" for f in flags):
            risk_level = "HIGH"
        elif any(f["severity"] == "MEDIUM" for f in flags):
            risk_level = "MEDIUM"
        elif flags:
            risk_level = "LOW"

        return {
            "risk_level": risk_level,
            "flags": flags,
            "flag_count": len(flags),
        }

    def _cross_field_checks(self, fields: Dict, mrz: Dict) -> List[Dict]:
        flags = []
        checks = [
            ("surname", "surname"),
            ("date_of_birth", "date_of_birth"),
            ("doc_number", "passport_number"),
        ]
        for field_key, mrz_key in checks:
            f_val = str(fields.get(field_key, "")).strip().upper()
            m_val = str(mrz.get(mrz_key, "")).strip().upper()
            if f_val and m_val and f_val != m_val:
                flags.append({
                    "type": "CROSS_FIELD_MISMATCH",
                    "field": field_key,
                    "ocr_value": f_val,
                    "mrz_value": m_val,
                    "severity": "HIGH",
                    "description": f"OCR '{field_key}' conflicts with MRZ '{mrz_key}'",
                })
        return flags

    def _image_heuristics(self, image_path: str) -> List[Dict]:
        """Basic image analysis — placeholder for ELA / frequency analysis."""
        if not image_path or not os.path.exists(image_path):
            return []

        try:
            import cv2
            import numpy as np
            img = cv2.imread(image_path)
            if img is None:
                return []

            flags = []
            # Check for unusual JPEG artifacts (very naive heuristic)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()

            if laplacian_var < 20:
                flags.append({
                    "type": "LOW_SHARPNESS",
                    "severity": "LOW",
                    "description": "Image unusually blurry — possible copy of copy",
                    "value": round(laplacian_var, 2),
                })
            return flags
        except Exception:
            return []
