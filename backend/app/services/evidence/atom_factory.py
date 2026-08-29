"""Evidence Atom Factory — generates structured signed evidence from all subsystems."""
from typing import List, Dict, Any


class EvidenceAtomFactory:
    def generate_all(
        self,
        documents: List[Any],
        graph: Dict[str, Any],
        consistency_findings: List[Dict],
        freshness_findings: List[Dict],
    ) -> List[Dict[str, Any]]:
        atoms = []
        atoms += self._from_documents(documents)
        atoms += self._from_consistency(consistency_findings)
        atoms += self._from_freshness(freshness_findings)
        atoms += self._from_graph(graph)
        return atoms

    def _from_documents(self, documents: List[Any]) -> List[Dict]:
        atoms = []
        for doc in documents:
            doc_type = getattr(doc, "doc_type", "UNKNOWN")

            # OCR quality atom
            conf = getattr(doc, "ocr_confidence", None) or 0.0
            atoms.append({
                "source": "OCR_EXTRACTION",
                "category": "DOCUMENT",
                "finding": f"{doc_type} OCR extraction {'successful' if conf > 0.7 else 'low confidence'}",
                "detail": f"Confidence: {conf:.0%}",
                "score_contribution": 10.0 if conf > 0.7 else -5.0,
                "weight": 1.0,
                "verdict": "SUPPORTS_CLEAR" if conf > 0.7 else "RAISES_CONCERN",
                "payload": {"doc_id": doc.id, "doc_type": doc_type, "confidence": conf},
                "freshness_state": None,
            })

            # Validation atom
            val_passed = getattr(doc, "validation_passed", None)
            if val_passed is not None:
                issues = (getattr(doc, "validation_issues", None) or {}).get("violations", [])
                atoms.append({
                    "source": "DOCUMENT_VALIDATION",
                    "category": "DOCUMENT",
                    "finding": f"{doc_type} validation {'passed' if val_passed else f'failed ({len(issues)} issues)'}",
                    "detail": "; ".join(i.get("message", "") for i in issues[:3]) if issues else None,
                    "score_contribution": 15.0 if val_passed else -20.0,
                    "weight": 1.5,
                    "verdict": "SUPPORTS_CLEAR" if val_passed else "RAISES_CONCERN",
                    "payload": {"doc_id": doc.id, "issues": issues},
                    "freshness_state": None,
                })

            # Tamper atom
            tamper = getattr(doc, "tamper_flags", None) or {}
            risk = tamper.get("risk_level", "NONE")
            flag_count = tamper.get("flag_count", 0)
            score_map = {"NONE": 20.0, "LOW": -5.0, "MEDIUM": -25.0, "HIGH": -50.0}
            verdict_map = {"NONE": "SUPPORTS_CLEAR", "LOW": "RAISES_CONCERN",
                          "MEDIUM": "RAISES_CONCERN", "HIGH": "RAISES_CONCERN"}
            atoms.append({
                "source": "TAMPER_ANALYSIS",
                "category": "DOCUMENT",
                "finding": f"{doc_type} tamper analysis: {risk} risk ({flag_count} flags)",
                "detail": "; ".join(f.get("description","") for f in tamper.get("flags",[])[:2]),
                "score_contribution": score_map.get(risk, 0.0),
                "weight": 2.0,
                "verdict": verdict_map.get(risk, "NEUTRAL"),
                "payload": {"doc_id": doc.id, "tamper_flags": tamper},
                "freshness_state": None,
            })
        return atoms

    def _from_consistency(self, findings: List[Dict]) -> List[Dict]:
        atoms = []
        if not findings:
            atoms.append({
                "source": "CROSS_DOC_CONSISTENCY",
                "category": "CONSISTENCY",
                "finding": "All cross-document fields are consistent",
                "score_contribution": 25.0,
                "weight": 2.0,
                "verdict": "SUPPORTS_CLEAR",
                "payload": {},
                "freshness_state": None,
            })
        else:
            for f in findings:
                severity = f.get("severity", "LOW")
                score = {"HIGH": -40.0, "MEDIUM": -20.0, "LOW": -10.0}.get(severity, -10.0)
                atoms.append({
                    "source": "CROSS_DOC_CONSISTENCY",
                    "category": "CONSISTENCY",
                    "finding": f.get("description", "Cross-document inconsistency detected"),
                    "detail": f"Severity: {severity}",
                    "score_contribution": score,
                    "weight": 2.0,
                    "verdict": "RAISES_CONCERN",
                    "payload": f,
                    "freshness_state": None,
                })
        return atoms

    def _from_freshness(self, findings: List[Dict]) -> List[Dict]:
        atoms = []
        for f in findings:
            state = f.get("freshness_state", "UNAVAILABLE")
            score_map = {
                "VERIFIED_FRESH": 20.0,
                "VERIFIED_STALE": -10.0,
                "UNAVAILABLE": -5.0,
                "CONFIRMED_ADVERSE": -60.0,
            }
            verdict_map = {
                "VERIFIED_FRESH": "SUPPORTS_CLEAR",
                "VERIFIED_STALE": "RAISES_CONCERN",
                "UNAVAILABLE": "NEUTRAL",
                "CONFIRMED_ADVERSE": "RAISES_CONCERN",
            }
            atoms.append({
                "source": "FRESHNESS",
                "category": "AUTHORITATIVE",
                "finding": f.get("finding", f"Freshness: {state}"),
                "detail": f.get("detail"),
                "score_contribution": score_map.get(state, 0.0),
                "weight": 1.5,
                "verdict": verdict_map.get(state, "NEUTRAL"),
                "payload": f,
                "freshness_state": state,
            })
        return atoms

    def _from_graph(self, graph: Dict) -> List[Dict]:
        nodes = graph.get("nodes", [])
        doc_count = sum(1 for n in nodes if n.get("type") == "document")
        if doc_count > 1:
            return [{
                "source": "IDENTITY_GRAPH",
                "category": "CONSISTENCY",
                "finding": f"Identity graph built with {doc_count} documents",
                "score_contribution": 5.0 * doc_count,
                "weight": 1.0,
                "verdict": "SUPPORTS_CLEAR",
                "payload": {"node_count": len(nodes), "doc_count": doc_count},
                "freshness_state": None,
            }]
        return []
