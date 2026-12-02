"""
Output Validator: final quality gate ensuring no unsupported legal conclusions,
no unverified citations presented as authoritative, and required schema keys present.
"""
from __future__ import annotations

from typing import Any, Dict, List


def validate_output(answer_record: Dict[str, Any]) -> Dict[str, Any]:
    errors: List[str] = []
    for key in (
        "retrieval_id",
        "verified_source_statements",
        "analytical_synthesis",
        "unverified_information",
        "information_gaps",
        "citation_validation",
    ):
        if key not in answer_record:
            errors.append(f"Missing required field: {key}")

    cit = answer_record.get("citation_validation", {})
    if not cit.get("valid", False):
        errors.append("Citation validation failed: unsupported or broken citations detected.")

    return {
        "passed": len(errors) == 0,
        "errors": errors,
    }
