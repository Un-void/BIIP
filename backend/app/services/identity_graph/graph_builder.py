"""Identity Graph Builder — connects cross-document identity nodes."""
from typing import List, Dict, Any


IDENTITY_FIELDS = ["surname", "given_names", "date_of_birth", "nationality", "passport_number", "doc_number"]


class IdentityGraphBuilder:
    def build(self, documents: List[Any]) -> Dict[str, Any]:
        """
        Build a person-centric identity graph connecting all document fields.
        Returns a dict suitable for JSON serialization and React Flow rendering.
        """
        nodes = []
        edges = []
        person_node = {
            "id": "person",
            "type": "person",
            "label": "Traveler",
            "data": {},
        }
        nodes.append(person_node)

        # Collect field values across documents
        field_values: Dict[str, Dict[str, Any]] = {}

        for doc in documents:
            fields = getattr(doc, "extracted_fields", None) or {}
            mrz = getattr(doc, "mrz_data", None) or {}
            doc_id = f"doc_{doc.id}"
            doc_type = getattr(doc, "doc_type", "UNKNOWN")

            doc_node = {
                "id": doc_id,
                "type": "document",
                "label": doc_type,
                "data": {
                    "doc_type": doc_type,
                    "doc_id": doc.id,
                    "validation_passed": getattr(doc, "validation_passed", None),
                    "tamper_flags": getattr(doc, "tamper_flags", None),
                },
            }
            nodes.append(doc_node)
            edges.append({"source": "person", "target": doc_id, "label": "HAS_DOCUMENT"})

            # Track field values per document
            all_fields = {**fields, **mrz}
            for field in IDENTITY_FIELDS:
                val = all_fields.get(field)
                if val:
                    if field not in field_values:
                        field_values[field] = {}
                    field_values[field][doc_id] = str(val).strip().upper()

        # Add field nodes and connect documents that share field values
        for field, doc_vals in field_values.items():
            unique_vals = list(set(doc_vals.values()))
            for val in unique_vals:
                field_node_id = f"field_{field}_{val[:20]}"
                if not any(n["id"] == field_node_id for n in nodes):
                    nodes.append({
                        "id": field_node_id,
                        "type": "field",
                        "label": f"{field}: {val}",
                        "data": {"field": field, "value": val},
                    })
                for doc_id, doc_val in doc_vals.items():
                    if doc_val == val:
                        edges.append({
                            "source": doc_id,
                            "target": field_node_id,
                            "label": field,
                        })

        # Mark inconsistent field nodes
        inconsistencies = []
        for field, doc_vals in field_values.items():
            unique_vals = set(doc_vals.values())
            if len(unique_vals) > 1:
                inconsistencies.append({
                    "field": field,
                    "values": dict(doc_vals),
                    "conflict": True,
                })

        return {
            "nodes": nodes,
            "edges": edges,
            "inconsistencies": inconsistencies,
            "document_count": len(documents),
        }
