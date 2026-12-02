"""
Evidence Selector: strictly separates party arguments, evidentiary material,
judicial findings, judicial reasoning, outcomes, annotator notes, and AI suggestions.
"""
from __future__ import annotations

from typing import Any, Dict, List


def select_and_separate_evidence(records: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    buckets: Dict[str, List[Dict[str, Any]]] = {
        "party_arguments": [],
        "evidentiary_material": [],
        "judicial_findings": [],
        "judicial_reasoning": [],
        "judicial_conclusions": [],
        "legal_issues": [],
        "ai_suggested": [],
        "disputed": [],
    }
    for rec in records:
        status = rec.get("verification_status")
        mtype = rec.get("memory_type")
        if status == "AI_SUGGESTED":
            buckets["ai_suggested"].append(rec)
            continue
        if status == "DISPUTED":
            buckets["disputed"].append(rec)
            continue

        if mtype == "PARTY_ARGUMENT":
            buckets["party_arguments"].append(rec)
        elif mtype == "EVIDENCE_ITEM":
            buckets["evidentiary_material"].append(rec)
        elif mtype == "JUDICIAL_FINDING":
            buckets["judicial_findings"].append(rec)
        elif mtype == "JUDICIAL_REASONING":
            buckets["judicial_reasoning"].append(rec)
        elif mtype == "OUTCOME":
            buckets["judicial_conclusions"].append(rec)
        elif mtype == "LEGAL_ISSUE":
            buckets["legal_issues"].append(rec)

    return buckets
