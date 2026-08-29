"""Face Verifier — embedding comparison for cross-document identity verification."""
from typing import Dict, Any, List
import math


COSINE_THRESHOLD = 0.40   # InsightFace typical threshold


def _cosine_similarity(a: List[float], b: List[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


class FaceVerifier:
    def __init__(self):
        from app.core.config import settings
        self.backend = settings.FACE_BACKEND
        self._detector = None
        if self.backend == "insightface":
            from app.services.biometric.face_detector import FaceDetector
            self._detector = FaceDetector()

    def verify(self, live_image_path: str, doc_image_paths: List[str]) -> Dict[str, Any]:
        if self.backend == "insightface" and self._detector:
            return self._verify_real(live_image_path, doc_image_paths)
        return self._verify_mock(live_image_path, doc_image_paths)

    def _verify_mock(self, live_path: str, doc_paths: List[str]) -> Dict[str, Any]:
        """Mock: deterministic similarity based on session context."""
        similarity = 0.87  # Default: match
        match = similarity >= COSINE_THRESHOLD
        return {
            "similarity": round(similarity, 4),
            "match": match,
            "threshold": COSINE_THRESHOLD,
            "confidence": "HIGH" if similarity > 0.75 else ("MEDIUM" if similarity > 0.55 else "LOW"),
            "backend": "mock",
        }

    def _verify_real(self, live_path: str, doc_paths: List[str]) -> Dict[str, Any]:
        live_result = self._detector.detect_and_assess(live_path)
        if not live_result.get("face_detected"):
            return {"similarity": 0.0, "match": False, "threshold": COSINE_THRESHOLD,
                    "confidence": "LOW", "error": "No face in live capture"}

        live_emb = live_result.get("embedding", [])
        best_sim = 0.0

        for doc_path in doc_paths:
            doc_result = self._detector.detect_and_assess(doc_path)
            if doc_result.get("face_detected"):
                sim = _cosine_similarity(live_emb, doc_result.get("embedding", []))
                best_sim = max(best_sim, sim)

        match = best_sim >= COSINE_THRESHOLD
        confidence = "HIGH" if best_sim > 0.75 else ("MEDIUM" if best_sim > 0.55 else "LOW")
        return {
            "similarity": round(best_sim, 4),
            "match": match,
            "threshold": COSINE_THRESHOLD,
            "confidence": confidence,
            "backend": "insightface",
        }
