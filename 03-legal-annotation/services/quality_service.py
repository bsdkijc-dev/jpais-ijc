"""Six-dimension annotation quality evaluation service (never collapsed into a single score)."""

from __future__ import annotations

import uuid
from typing import Any

from services.provenance_service import verify_source_evidence_integrity


CORE_EXPECTED_TYPES = {
    "CASE_IDENTIFICATION",
    "PARTY_ALLEGATION",
    "EVIDENTIARY_MATERIAL",
    "LEGAL_ISSUE",
    "LEGAL_RULE",
    "JUDICIAL_REASONING",
    "DISPOSITION",
}


def evaluate_annotation_quality(
    judgment_id: str,
    annotations: list[dict[str, Any]],
    full_document_text: str | None = None,
    reviewer_agreement_score: float | None = None,
) -> dict[str, Any]:
    if not annotations:
        return {
            "quality_run_id": f"QUAL-{uuid.uuid4().hex[:10].upper()}",
            "judgment_id": judgment_id,
            "completeness_score": 0.0,
            "source_fidelity_score": 0.0,
            "classification_consistency_score": 0.0,
            "provenance_completeness_score": 0.0,
            "reviewer_agreement_score": reviewer_agreement_score,
            "extraction_reliability_score": 0.0,
            "details": {"annotation_count": 0},
        }

    present_types = {a.get("annotation_type") for a in annotations}
    completeness = round(len(present_types & CORE_EXPECTED_TYPES) / len(CORE_EXPECTED_TYPES), 4)

    fidelity_ok = 0
    provenance_ok = 0
    consistency_ok = 0
    non_rejected = 0

    for ann in annotations:
        ev_list = ann.get("source_evidence", [])
        if ev_list and all(verify_source_evidence_integrity(ev, full_document_text)[0] for ev in ev_list):
            fidelity_ok += 1

        if ev_list and all(
            ev.get("document_id") and ev.get("source_text_hash") and ev.get("extraction_method")
            for ev in ev_list
        ):
            provenance_ok += 1

        # Consistency: check no allegation/finding conflation in label vs annotation_type
        ann_type = ann.get("annotation_type", "")
        label = str(ann.get("content", {}).get("label", "")).upper()
        if not (ann_type == "COURT_FINDING" and "ALLEG" in label):
            consistency_ok += 1

        if ann.get("review_status") != "REJECTED":
            non_rejected += 1

    total = len(annotations)
    return {
        "quality_run_id": f"QUAL-{uuid.uuid4().hex[:10].upper()}",
        "judgment_id": judgment_id,
        "completeness_score": completeness,
        "source_fidelity_score": round(fidelity_ok / total, 4),
        "classification_consistency_score": round(consistency_ok / total, 4),
        "provenance_completeness_score": round(provenance_ok / total, 4),
        "reviewer_agreement_score": reviewer_agreement_score,
        "extraction_reliability_score": round(non_rejected / total, 4),
        "details": {
            "annotation_count": total,
            "present_core_types": sorted(present_types & CORE_EXPECTED_TYPES),
            "missing_core_types": sorted(CORE_EXPECTED_TYPES - present_types),
        },
    }
