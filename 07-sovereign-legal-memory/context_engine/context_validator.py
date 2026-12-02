"""
Context Validator: ensures assembled context contains all 10 required sections
and does not mix AI_SUGGESTED records into verified buckets.
"""
from __future__ import annotations

from typing import Any, Dict, List


REQUIRED_CONTEXT_KEYS = [
    "query_interpretation",
    "relevant_judgments",
    "relevant_provisions",
    "relevant_annotations",
    "related_concepts",
    "graph_relationships",
    "historical_legal_context",
    "source_provenance",
    "verification_summary",
    "gaps_and_conflicts",
]


def validate_context(context: Dict[str, Any]) -> Dict[str, Any]:
    missing_keys = [k for k in REQUIRED_CONTEXT_KEYS if k not in context]
    mixing_violations: List[str] = []
    annotations = context.get("relevant_annotations", {})
    for bucket_name in ("party_arguments", "evidentiary_material", "judicial_findings", "judicial_reasoning", "judicial_conclusions", "legal_issues"):
        for item in annotations.get(bucket_name, []):
            if item.get("verification_status") in {"AI_SUGGESTED", "DISPUTED", "REJECTED"}:
                mixing_violations.append(f"{item['memory_id']} ({item['verification_status']}) leaked into {bucket_name}")

    return {
        "valid": not missing_keys and not mixing_violations,
        "missing_keys": missing_keys,
        "mixing_violations": mixing_violations,
    }
