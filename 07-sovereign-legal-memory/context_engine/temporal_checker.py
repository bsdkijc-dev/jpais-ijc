"""
Temporal Checker: validates effective dates of provisions against judgment or query dates
and flags historical vs. current mismatches or uncertain provisions.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from src.temporal_retriever import TemporalRetriever


def check_temporal_context(
    temporal_retriever: TemporalRetriever,
    records: List[Dict[str, Any]],
    target_date: Optional[str] = None,
) -> Dict[str, Any]:
    historical_context: List[Dict[str, Any]] = []
    warnings: List[str] = []

    anchor_date = target_date
    if not anchor_date:
        dates = [r["decision_date"] for r in records if r.get("decision_date")]
        anchor_date = max(dates) if dates else None

    if anchor_date:
        applicable = temporal_retriever.get_provisions_effective_on(anchor_date)
        historical_context.extend(applicable)

    for rec in records:
        v_from = rec.get("valid_from")
        v_until = rec.get("valid_until")
        dec_date = rec.get("decision_date")
        if dec_date and v_until and dec_date <= v_until:
            warnings.append(
                f"{rec['memory_id']} ({rec.get('source_judgment_id')}) was decided on {dec_date} under a historical provision valid until {v_until}."
            )
        if rec.get("verification_status") == "PENDING_HUMAN_REVIEW" and not v_from:
            warnings.append(f"{rec['memory_id']} has unverified temporal validity.")

    return {
        "anchor_date": anchor_date,
        "applicable_provisions": historical_context,
        "temporal_warnings": warnings,
    }
