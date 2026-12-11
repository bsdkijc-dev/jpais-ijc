"""Tests 22, 23: inter-annotator agreement calculation and disagreement escalation/adjudication."""

from __future__ import annotations

import json
from pathlib import Path

from database.models import AnnotationDatabase
from verification.adjudication import AdjudicationService
from verification.discrepancy_manager import DiscrepancyManager
from verification.reviewer_agreement import evaluate_agreement, fleiss_kappa


EXAMPLE_PATH = Path(__file__).resolve().parent.parent / "examples" / "synthetic_annotation.json"


def test_inter_annotator_agreement_metrics_and_mode_separation() -> None:
    labels_a = ["LEGAL_ISSUE", "COURT_FINDING", "PARTY_ALLEGATION", "DISPOSITION", "LEGAL_RULE", "LEGAL_ISSUE"]
    labels_b = ["LEGAL_ISSUE", "PARTY_ALLEGATION", "PARTY_ALLEGATION", "DISPOSITION", "LEGAL_RULE", "LEGAL_ISSUE"]

    res = evaluate_agreement(labels_a=labels_a, labels_b=labels_b, annotation_mode="INDEPENDENT_ANNOTATION")
    assert res["percentage_agreement"] == round(5 / 6, 4)
    assert res["cohens_kappa"] is not None and res["cohens_kappa"] > 0.7
    assert "COURT_FINDING -> PARTY_ALLEGATION" in res["category_disagreements"]

    # Fleiss' kappa with 3 raters across 5 items
    matrix = [
        ["LEGAL_ISSUE", "LEGAL_ISSUE", "LEGAL_ISSUE"],
        ["COURT_FINDING", "PARTY_ALLEGATION", "COURT_FINDING"],
        ["DISPOSITION", "DISPOSITION", "DISPOSITION"],
        ["LEGAL_RULE", "LEGAL_RULE", "LEGAL_RULE"],
        ["EVIDENTIARY_MATERIAL", "EVIDENTIARY_MATERIAL", "EVIDENTIARY_MATERIAL"],
    ]
    fk, note = fleiss_kappa(matrix)
    assert fk is not None and note is None

    # Small sample guard (<5)
    small = evaluate_agreement(labels_a=["A", "B"], labels_b=["A", "A"])
    assert small["cohens_kappa"] is None


def test_disagreement_escalation_and_adjudication(memory_db: AnnotationDatabase) -> None:
    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    memory_db.save_annotation(record)

    dm = DiscrepancyManager(memory_db)
    disc = dm.report_discrepancy(
        annotation_id=record["annotation_id"],
        discrepancy_type="SEMANTIC_BOUNDARY_CONFLICT",
        reported_by="REV-HUMAN-02",
        reviewer_a_label="COURT_FINDING",
        reviewer_b_label="PARTY_ALLEGATION",
        severity="HIGH",
    )
    assert disc["status"] == "ESCALATED"

    adj = AdjudicationService(memory_db)
    out = adj.adjudicate(
        discrepancy=disc,
        annotation=record,
        adjudicator_id="ADJ-SENIOR-01",
        resolved_status="VERIFIED_WITH_CORRECTIONS",
        final_semantic_category="PARTY_ALLEGATION",
        adjudication_rationale="Passage is under DUDUK PERKARA and reflects party assertion.",
    )
    assert out["discrepancy"]["status"] == "RESOLVED"
    assert out["annotation"]["annotation_type"] == "PARTY_ALLEGATION"
    assert out["annotation"]["review_status"] == "VERIFIED_WITH_CORRECTIONS"
