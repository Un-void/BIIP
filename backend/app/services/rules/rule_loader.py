"""Rule Loader — loads config-driven validation rules from YAML files."""
import os
import json
from typing import List, Dict, Any

RULES_DIR = os.path.join(os.path.dirname(__file__), "../../../../configuration/rules")


class RuleLoader:
    def __init__(self):
        self._cache: Dict[str, List[Dict]] = {}
        self._load_all()

    def _load_all(self):
        if not os.path.exists(RULES_DIR):
            return
        for filename in os.listdir(RULES_DIR):
            if filename.endswith(".json"):
                doc_type = filename.replace("_rules.json", "").upper()
                path = os.path.join(RULES_DIR, filename)
                try:
                    with open(path) as f:
                        self._cache[doc_type] = json.load(f)
                except Exception as e:
                    print(f"[RuleLoader] Failed to load {filename}: {e}")

    def get_rules(self, doc_type: str) -> List[Dict[str, Any]]:
        return self._cache.get(doc_type.upper(), self._default_rules(doc_type))

    def _default_rules(self, doc_type: str) -> List[Dict]:
        base = [
            {"field": "surname", "type": "required"},
            {"field": "date_of_birth", "type": "required"},
        ]
        if doc_type in ("PASSPORT", "VISA"):
            base += [
                {"field": "date_of_expiry", "type": "not_expired"},
                {"field": "passport_number", "type": "required"},
                {"field": "surname", "type": "mrz_match"},
                {"field": "date_of_birth", "type": "mrz_match"},
            ]
        return base
