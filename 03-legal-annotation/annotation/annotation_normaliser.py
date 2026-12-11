"""Normalises candidate extractions into canonical schema v1.0 annotation records."""

from __future__ import annotations

import uuid
from typing import Any

from database.models import utc_now_iso
from services.confidence_service import assess_confidence


def normalise_candidate(
    raw: dict[str, Any],
    *,
    judgment_id: str,
    jurisdiction_domain: str = "GENERAL_CIVIL",
    classification: str = "S0_SYNTHETIC",
    origin: str = "RULE_BASED_EXTRACTED",
) -> dict[str, Any]:
    """Convert raw extractor output into a canonical schema v1.0 candidate record."""
    if origin in ("AI_SUGGESTED", "RULE_BASED_EXTRACTED"):
        # Mandatory: machine-generated candidates must remain PENDING_HUMAN_REVIEW
        review_status = "PENDING_HUMAN_REVIEW"
    else:
        review_status = raw.get("review_status", "DRAFT")

    ev_list = raw.get("source_evidence", [])
    ocr_status = ev_list[0].get("ocr_status", "NATIVE_TEXT") if ev_list else "NATIVE_TEXT"
    has_coords = bool(ev_list and ev_list[0].get("page_number") is not None)

    conf_info = assess_confidence(
        base_score=float(raw.get("confidence", 0.70)),
        basis=raw.get("confidence_basis", "Rule-based extraction"),
        ocr_status=ocr_status,
        has_coordinates=has_coords,
    )

    ann_id = raw.get("annotation_id") or f"ANN-{judgment_id}-{uuid.uuid4().hex[:8].upper()}"
    content = {
        "label": raw.get("label", raw["annotation_type"]),
        "description": raw.get("description", ""),
    }
    for extra_key in (
        "fact_category",
        "determined_by_court",
        "evidence_type",
        "judicial_treatment",
        "issue_category",
        "court_addressed",
        "legislation_name",
        "court_relied_upon",
        "citation_role",
        "precedent_citation",
        "reasoning_type",
        "courts_reasoning",
        "outcome_category",
        "main_disposition",
    ):
        if extra_key in raw:
            content[extra_key] = raw[extra_key]

    return {
        "annotation_id": ann_id,
        "judgment_id": judgment_id,
        "schema_version": "1.0",
        "annotation_version": 1,
        "jurisdiction_domain": jurisdiction_domain,
        "annotation_type": raw["annotation_type"],
        "semantic_category": raw.get("semantic_category", raw["annotation_type"]),
        "classification": classification,
        "content": content,
        "source_evidence": ev_list,
        "origin": origin,
        "confidence": conf_info["confidence"],
        "confidence_level": conf_info["confidence_level"],
        "confidence_basis": conf_info["confidence_basis"],
        "requires_escalation": conf_info["requires_escalation"],
        "escalation_reason": conf_info["escalation_reason"],
        "review_status": review_status,
        "reviewer_decision": None,
        "original_candidate_output": None,
        "is_analytical_interpretation": raw["annotation_type"] == "ANNOTATOR_INTERPRETATION",
        "created_at": utc_now_iso(),
    }
