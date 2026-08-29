"""Evidence Fusion Engine — additive evidence trail → recommendation."""
from typing import List, Dict, Any


SCORE_THRESHOLDS = {
    "LOW_CONCERN": 50.0,
    "SECONDARY_INSPECTION": 20.0,
    "HIGH_CONCERN": 0.0,
    # Below 0 → HIGH_CONCERN; insufficient if < 2 atoms
}


class EvidenceFusionEngine:
    def fuse(self, atoms: List[Dict[str, Any]]) -> Dict[str, Any]:
        if len(atoms) < 2:
            return {
                "recommendation": "INSUFFICIENT_EVIDENCE",
                "overall_score": 0.0,
                "confidence": 0.0,
                "summary": {"reason": "Fewer than 2 evidence atoms"},
            }

        # Weighted additive fusion
        total_weight = sum(a.get("weight", 1.0) for a in atoms)
        weighted_score = sum(a.get("score_contribution", 0.0) * a.get("weight", 1.0) for a in atoms)
        overall_score = weighted_score / total_weight if total_weight > 0 else 0.0

        concern_count = sum(1 for a in atoms if a.get("verdict") == "RAISES_CONCERN")
        clear_count = sum(1 for a in atoms if a.get("verdict") == "SUPPORTS_CLEAR")

        # Recommendation decision
        if overall_score >= SCORE_THRESHOLDS["LOW_CONCERN"] and concern_count == 0:
            recommendation = "LOW_CONCERN"
        elif overall_score >= SCORE_THRESHOLDS["SECONDARY_INSPECTION"] and concern_count <= 1:
            recommendation = "SECONDARY_INSPECTION"
        elif concern_count >= 2 or overall_score < SCORE_THRESHOLDS["HIGH_CONCERN"]:
            recommendation = "HIGH_CONCERN"
        else:
            recommendation = "SECONDARY_INSPECTION"

        # Confidence based on evidence completeness
        categories_present = set(a.get("category") for a in atoms)
        expected = {"DOCUMENT", "CONSISTENCY", "AUTHORITATIVE"}
        coverage = len(categories_present & expected) / len(expected)
        confidence = round(coverage * min(abs(overall_score) / 100.0 + 0.4, 1.0), 3)

        summary = {
            "total_atoms": len(atoms),
            "concern_atoms": concern_count,
            "clear_atoms": clear_count,
            "neutral_atoms": len(atoms) - concern_count - clear_count,
            "categories_covered": list(categories_present),
            "weighted_score": round(overall_score, 3),
        }

        return {
            "recommendation": recommendation,
            "overall_score": round(overall_score, 3),
            "confidence": confidence,
            "summary": summary,
        }
