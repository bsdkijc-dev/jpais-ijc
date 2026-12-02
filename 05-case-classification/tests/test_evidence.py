"""Tests for evidence provenance, missing passage handling, and annotation-assisted classification."""

from __future__ import annotations

import json
from pathlib import Path

from src.classification_engine import ClassificationEngine
from src.models import ReviewStatus

ROOT = Path(__file__).resolve().parent.parent


def _load_pilot():
    return json.loads((ROOT / "datasets" / "synthetic" / "pilot_judgments.json").read_text(encoding="utf-8"))


def test_17_missing_source_passage_marks_needs_source_review():
    engine = ClassificationEngine()
    # SYN-2026-014 has empty full_text and an annotation with passage_text=None
    res = engine.classify_judgment(_load_pilot()[13], dry_run=True)
    issue_recs = [c for c in res["classifications"] if c.classification_dimension == "legal_issue"]
    assert issue_recs
    assert issue_recs[0].review_status == ReviewStatus.NEEDS_SOURCE_REVIEW.value


def test_18_evidence_provenance_no_fabricated_pages():
    engine = ClassificationEngine()
    res = engine.classify_judgment(_load_pilot()[0], dry_run=True)
    for rec in res["classifications"]:
        assert len(rec.supporting_evidence) >= 1
        for ev in rec.supporting_evidence:
            assert ev.page_number is None  # Never fabricated


def test_23_annotation_assisted_classification():
    engine = ClassificationEngine()
    res = engine.classify_judgment(_load_pilot()[4], dry_run=True)
    pri = [c for c in res["classifications"] if c.classification_dimension == "legal_principle"]
    assert pri
    assert pri[0].classification_method == "ANNOTATION_ASSISTED"
    assert pri[0].confidence_type == "ANNOTATION_WEIGHT"
