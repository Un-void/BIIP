"""Document Validator — rule-based field validation."""
from typing import Dict, Any, List
from app.services.rules.rule_loader import RuleLoader

rule_loader = RuleLoader()


class DocumentValidator:
    def validate(self, doc_type: str, fields: Dict[str, Any], mrz: Dict[str, Any]) -> Dict[str, Any]:
        issues = []
        rules = rule_loader.get_rules(doc_type)

        for rule in rules:
            field = rule.get("field")
            rule_type = rule.get("type")
            value = fields.get(field) or mrz.get(field)

            if rule_type == "required":
                if not value:
                    issues.append({"field": field, "rule": "required", "message": f"{field} is missing"})

            elif rule_type == "not_expired":
                if value:
                    from datetime import date
                    try:
                        parts = str(value).split("-")
                        exp = date(int(parts[0]), int(parts[1]), int(parts[2]))
                        if exp < date.today():
                            issues.append({"field": field, "rule": "not_expired",
                                           "message": f"Document expired on {value}"})
                    except Exception:
                        issues.append({"field": field, "rule": "date_parse_error", "message": f"Cannot parse date: {value}"})

            elif rule_type == "mrz_match":
                ocr_val = str(fields.get(field, "")).strip().upper()
                mrz_val = str(mrz.get(field, "")).strip().upper()
                if ocr_val and mrz_val and ocr_val != mrz_val:
                    issues.append({"field": field, "rule": "mrz_match",
                                   "message": f"OCR value '{ocr_val}' does not match MRZ value '{mrz_val}'"})

        return {
            "passed": len(issues) == 0,
            "issues": {"violations": issues, "total": len(issues)},
        }
