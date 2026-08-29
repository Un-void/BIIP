"""Face Detector — detection, quality assessment, embedding extraction."""
from typing import Dict, Any, List
import os


class FaceDetector:
    def __init__(self):
        from app.core.config import settings
        self.backend = settings.FACE_BACKEND
        self._model = None
        if self.backend == "insightface":
            self._init_insightface()

    def _init_insightface(self):
        try:
            import insightface
            from insightface.app import FaceAnalysis
            self._model = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
            self._model.prepare(ctx_id=0, det_size=(640, 640))
        except ImportError:
            print("[Biometric] InsightFace not installed — falling back to mock")
            self.backend = "mock"

    def detect_and_assess(self, image_path: str) -> Dict[str, Any]:
        if self.backend == "insightface":
            return self._detect_insightface(image_path)
        return self._mock_detect(image_path)

    def _mock_detect(self, image_path: str) -> Dict[str, Any]:
        """Deterministic mock — always detects one face with good quality."""
        import random
        rng = random.Random(hash(image_path) % 1000)
        quality_score = round(rng.uniform(0.75, 0.98), 3)
        return {
            "face_detected": True,
            "face_count": 1,
            "quality_score": quality_score,
            "quality_passed": quality_score >= 0.70,
            "quality_issues": [] if quality_score >= 0.70 else ["Low illumination"],
            # Mock embedding — 512-dim zeros (placeholder)
            "embedding": [0.0] * 512,
            "bbox": [120, 80, 380, 420],
            "backend": "mock",
        }

    def _detect_insightface(self, image_path: str) -> Dict[str, Any]:
        import cv2
        img = cv2.imread(image_path)
        faces = self._model.get(img)
        if not faces:
            return {"face_detected": False, "face_count": 0, "quality_score": 0.0,
                    "quality_passed": False, "quality_issues": ["No face detected"], "embedding": None}
        face = faces[0]
        emb = face.embedding.tolist() if face.embedding is not None else []
        return {
            "face_detected": True,
            "face_count": len(faces),
            "quality_score": float(face.det_score),
            "quality_passed": float(face.det_score) >= 0.70,
            "quality_issues": [] if float(face.det_score) >= 0.70 else ["Low detection confidence"],
            "embedding": emb,
            "bbox": face.bbox.tolist(),
            "backend": "insightface",
        }
