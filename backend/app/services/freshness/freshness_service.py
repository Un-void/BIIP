"""Freshness-Aware Verification Service."""
from typing import List, Dict, Any
from datetime import datetime, timezone
from app.core.config import settings


class FreshnessService:
    def evaluate(self, documents: List[Any]) -> List[Dict[str, Any]]:
        """
        Evaluate freshness state for each document's authoritative verification.
        Four states: VERIFIED_FRESH | VERIFIED_STALE | UNAVAILABLE | CONFIRMED_ADVERSE
        """
        findings = []

        for doc in documents:
            processed_at = getattr(doc, "processed_at", None)
            doc_type = getattr(doc, "doc_type", "UNKNOWN")

            if processed_at is None:
                findings.append({
                    "doc_id": doc.id,
                    "doc_type": doc_type,
                    "freshness_state": "UNAVAILABLE",
                    "finding": f"{doc_type} central verification not available (offline or not yet run)",
                    "detail": "All local checks completed; central verification pending connectivity",
                })
                continue

            age_seconds = (datetime.now(timezone.utc) - processed_at.replace(tzinfo=timezone.utc)).total_seconds()

            if age_seconds <= settings.FRESHNESS_STALE_SECONDS:
                state = "VERIFIED_FRESH"
                finding = f"{doc_type} verification is fresh (checked {int(age_seconds / 60)} minutes ago)"
            elif age_seconds <= settings.FRESHNESS_CRITICAL_SECONDS:
                state = "VERIFIED_STALE"
                finding = f"{doc_type} verification is stale (checked {int(age_seconds / 3600)} hours ago)"
            else:
                state = "CONFIRMED_ADVERSE"
                finding = f"{doc_type} verification critically outdated (>{settings.FRESHNESS_CRITICAL_SECONDS // 86400} days)"

            findings.append({
                "doc_id": doc.id,
                "doc_type": doc_type,
                "freshness_state": state,
                "finding": finding,
                "detail": f"Last verified: {processed_at.isoformat() if processed_at else 'Never'}",
            })

        # Default freshness if no documents
        if not findings:
            findings.append({
                "freshness_state": "UNAVAILABLE",
                "finding": "No documents present for freshness evaluation",
                "detail": None,
            })

        return findings
