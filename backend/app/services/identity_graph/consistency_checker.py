"""Consistency Checker — detects cross-document field contradictions."""
from typing import List, Dict, Any


CRITICAL_FIELDS = {
    "date_of_birth": "HIGH",
    "surname": "HIGH",
    "given_names": "MEDIUM",
    "nationality": "MEDIUM",
    "passport_number": "HIGH",
    "doc_number": "HIGH",
    "sex": "MEDIUM",
}


class ConsistencyChecker:
    def check(self, documents: List[Any], graph: Dict[str, Any]) -> List[Dict[str, Any]]:
        findings = []
        inconsistencies = graph.get("inconsistencies", [])

        for inc in inconsistencies:
            field = inc.get("field")
            severity = CRITICAL_FIELDS.get(field, "LOW")
            values = inc.get("values", {})
            findings.append({
                "type": "CROSS_DOC_INCONSISTENCY",
                "field": field,
                "severity": severity,
                "values_by_document": values,
                "description": f"Field '{field}' has conflicting values across documents: {list(set(values.values()))}",
            })

        return findings
