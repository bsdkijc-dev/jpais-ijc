"""Duplicate candidate review and source-preserving merge workflow."""

import datetime as dt
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from matching.exact_match import DuplicateMatch


@dataclass
class DuplicateDecision:
    match: DuplicateMatch
    decision: str  # MERGE, KEEP_SEPARATE, NEEDS_FURTHER_INVESTIGATION
    reviewer_role: str
    decision_note: str
    decided_at: str


def merge_duplicate_records(
    primary: Dict[str, Any],
    secondary: Dict[str, Any],
    decision: DuplicateDecision,
) -> Dict[str, Any]:
    """
    Merge secondary into primary while preserving all source references.
    Requires a documented human decision if the match is ambiguous.
    """
    if decision.match.is_ambiguous and (not decision.reviewer_role or not decision.decision_note):
        raise ValueError("Ambiguous duplicate merge requires a documented human decision (reviewer_role and decision_note).")

    if decision.decision != "MERGE":
        raise ValueError(f"Cannot merge when decision is '{decision.decision}'")

    merged = dict(primary)
    prov = dict(primary.get("provenance", {}))
    history = list(prov.get("transformation_history", []))
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    history.append({
        "timestamp": now,
        "action": "DUPLICATE_MERGED",
        "actor": decision.reviewer_role,
        "details": (
            f"Merged secondary record {secondary['metadata_id']} "
            f"(source_identifier={secondary.get('source_identifier')}, "
            f"source_document_id={secondary.get('source_document_id')}): {decision.decision_note}"
        ),
    })
    prov["transformation_history"] = history

    # Preserve additional source references in provenance
    extra_sources: List[Dict[str, Optional[str]]] = list(prov.get("additional_source_references", []))
    extra_sources.append({
        "source_identifier": secondary.get("source_identifier"),
        "source_document_id": secondary.get("source_document_id"),
        "source_url": secondary.get("provenance", {}).get("source_url"),
        "source_hash": secondary.get("provenance", {}).get("source_hash"),
    })
    prov["additional_source_references"] = extra_sources
    merged["provenance"] = prov
    return merged
