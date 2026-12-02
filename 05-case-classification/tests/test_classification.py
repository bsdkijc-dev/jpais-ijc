"""Tests for classification record creation, stable IDs, all 8 dimensions, rules, and E2E flow."""

from __future__ import annotations

import json
from pathlib import Path

from src.classification_engine import ClassificationEngine
from src.database import ClassificationDatabase
from src.models import ReviewStatus, stable_classification_id
from src.rule_engine import RuleEngine

ROOT = Path(__file__).resolve().parent.parent


def _load_pilot():
    return json.loads((ROOT / "datasets" / "synthetic" / "pilot_judgments.json").read_text(encoding="utf-8"))


def test_01_classification_record_creation():
    engine = ClassificationEngine()
    res = engine.classify_judgment(_load_pilot()[0], dry_run=True)
    assert len(res["classifications"]) >= 5
    for rec in res["classifications"]:
        assert rec.classification_id.startswith("JPAIS-CLS-")
        assert rec.review_status in (ReviewStatus.PENDING_HUMAN_REVIEW.value, ReviewStatus.NEEDS_SOURCE_REVIEW.value)


def test_02_stable_identifiers():
    id1 = stable_classification_id("SYN-2026-001", "legal_domain", "TAX-DOM-CRIMINAL", "1.0.0")
    id2 = stable_classification_id("SYN-2026-001", "legal_domain", "TAX-DOM-CRIMINAL", "1.0.0")
    id3 = stable_classification_id("SYN-2026-002", "legal_domain", "TAX-DOM-CRIMINAL", "1.0.0")
    assert id1 == id2
    assert id1 != id3


def test_03_legal_domain_classification():
    engine = ClassificationEngine()
    res = engine.classify_judgment(_load_pilot()[0], dry_run=True)
    domains = [c.taxonomy_concept_id for c in res["classifications"] if c.classification_dimension == "legal_domain"]
    assert "TAX-DOM-CRIMINAL" in domains


def test_04_case_type_classification_preserves_original():
    engine = ClassificationEngine()
    res = engine.classify_judgment(_load_pilot()[0], dry_run=True)
    ctypes = [c for c in res["classifications"] if c.classification_dimension == "case_type"]
    assert ctypes
    assert ctypes[0].original_source_label == "Pidana Khusus Tindak Pidana Korupsi"


def test_05_legal_issue_classification():
    engine = ClassificationEngine()
    res = engine.classify_judgment(_load_pilot()[0], dry_run=True)
    issues = [c.taxonomy_concept_id for c in res["classifications"] if c.classification_dimension == "legal_issue"]
    assert "TAX-ISS-CORRUPTION-STATE-LOSS" in issues


def test_06_principle_classification_epistemic_origin():
    engine = ClassificationEngine()
    res = engine.classify_judgment(_load_pilot()[0], dry_run=True)
    principles = [c for c in res["classifications"] if c.classification_dimension == "legal_principle"]
    assert principles
    assert principles[0].epistemic_qualifiers.get("principle_origin") == "EXPLICITLY_CITED"


def test_07_procedural_stage_classification():
    engine = ClassificationEngine()
    res = engine.classify_judgment(_load_pilot()[9], dry_run=True)
    stages = [c.taxonomy_concept_id for c in res["classifications"] if c.classification_dimension == "procedural_stage"]
    assert stages == ["TAX-STG-CASSATION"]


def test_08_evidence_classification_role():
    engine = ClassificationEngine()
    res = engine.classify_judgment(_load_pilot()[0], dry_run=True)
    ev_cls = [c for c in res["classifications"] if c.classification_dimension == "evidence_type"]
    assert ev_cls
    assert any(c.epistemic_qualifiers.get("evidence_role") == "ASSESSED" for c in ev_cls)


def test_09_judicial_reasoning_classification():
    engine = ClassificationEngine()
    res = engine.classify_judgment(_load_pilot()[4], dry_run=True)
    rsn = [c.taxonomy_concept_id for c in res["classifications"] if c.classification_dimension == "judicial_reasoning"]
    assert rsn


def test_10_outcome_classification_distinct_categories():
    engine = ClassificationEngine()
    res_acq = engine.classify_judgment(_load_pilot()[1], dry_run=True)
    res_dis = engine.classify_judgment(_load_pilot()[14], dry_run=True)
    out_acq = [c.taxonomy_concept_id for c in res_acq["classifications"] if c.classification_dimension == "outcome_remedy"]
    out_dis = [c.taxonomy_concept_id for c in res_dis["classifications"] if c.classification_dimension == "outcome_remedy"]
    assert "TAX-OUT-ACQUITTAL" in out_acq
    assert "TAX-OUT-DISCHARGE" in out_dis


def test_15_ambiguous_candidates_recorded():
    engine = ClassificationEngine()
    res = engine.classify_judgment(_load_pilot()[12], dry_run=True)
    assert len(res["classifications"]) > 0


def test_16_missing_metadata_handled_gracefully():
    engine = ClassificationEngine()
    res = engine.classify_judgment(
        {"judgment_id": "SYN-NO-META", "is_synthetic": True, "metadata": {}, "full_text": "Gugatan wanprestasi Pasal 1243 KUHPerdata."},
        dry_run=True,
    )
    assert any(c.taxonomy_concept_id == "TAX-ISS-BREACH-OF-CONTRACT" for c in res["classifications"])


def test_21_rule_versioning():
    re_eng = RuleEngine()
    assert re_eng.registry_version == "1.0.0"
    assert all("rule_version" in r for r in re_eng.rules)


def test_40_end_to_end_classification_workflow(tmp_path):
    db = ClassificationDatabase(tmp_path / "e2e.sqlite")
    db.initialise()
    engine = ClassificationEngine(db=db)
    res = engine.classify_judgment(_load_pilot()[0], dry_run=False)
    stored = db.fetch_classifications(judgment_id="SYN-2026-001")
    assert len(stored) == len(res["classifications"])
    assert all(s["review_status"] != "VERIFIED" for s in stored)
