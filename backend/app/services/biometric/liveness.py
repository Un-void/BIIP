"""Prototype Liveness Checker — passive liveness estimation."""
from typing import Dict, Any


class LivenessChecker:
    """
    PROTOTYPE-LEVEL liveness detection.
    WARNING: This is not iBeta certified. Do not use in production.
    Uses basic texture/reflection heuristics as a demo placeholder.
    """

    def check(self, image_path: str) -> Dict[str, Any]:
        from app.core.config import settings
        if settings.USE_MOCK_AI:
            return self._mock_check(image_path)
        return self._heuristic_check(image_path)

    def _mock_check(self, image_path: str) -> Dict[str, Any]:
        return {
            "score": 0.91,
            "passed": True,
            "method": "MOCK_PASSIVE",
            "warning": "PROTOTYPE ONLY — not production certified",
        }

    def _heuristic_check(self, image_path: str) -> Dict[str, Any]:
        """Very basic texture variance heuristic — NOT reliable for production."""
        try:
            import cv2
            import numpy as np
            img = cv2.imread(image_path)
            if img is None:
                return {"score": 0.0, "passed": False, "method": "HEURISTIC", "error": "Cannot read image"}
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            # Texture variance — printed photos tend to have lower local variance
            laplacian = cv2.Laplacian(gray, cv2.CV_64F)
            score = min(float(laplacian.var()) / 1000.0, 1.0)
            return {
                "score": round(score, 3),
                "passed": score > 0.3,
                "method": "LAPLACIAN_TEXTURE",
                "warning": "PROTOTYPE ONLY — not production certified",
            }
        except Exception as e:
            return {"score": 0.0, "passed": False, "error": str(e), "method": "HEURISTIC"}
