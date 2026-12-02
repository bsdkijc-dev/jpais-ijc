"""Tests for multi-label classification across legal issues, evidence, and reasoning."""

from __future__ import annotations

import json
from pathlib import Path

from src.classification_engine import ClassificationEngine

ROOT = Path(__file__).resolve().parent.parent


def test_13_multiple_labels_for_legal_issues():
    pilot = json.loads((ROOT / "datasets" / "synthetic" / "pilot_judgments.json").read_text(encoding="utf-8"))
    engine = ClassificationEngine()
    # SYN-2026-003 has both Wanprestasi (1243) and PMH (1365)
    res = engine.classify_judgment(pilot[2], dry_run=True)
    issues = {c.taxonomy_concept_id for c in res["classifications"] if c.classification_dimension == "legal_issue"}
    assert "TAX-ISS-BREACH-OF-CONTRACT" in issues
    assert "TAX-ISS-UNLAWFUL-ACT" in issues


def test_multilabel_outcome_and_remedy_preserved():
    pilot = json.loads((ROOT / "datasets" / "synthetic" / "pilot_judgments.json").read_text(encoding="utf-8"))
    engine = ClassificationEngine()
    # SYN-2026-003 has both Claim Granted and Compensation
    res = engine.classify_judgment(pilot[2], dry_run=True)
    outcomes = {c.taxonomy_concept_id for c in res["classifications"] if c.classification_dimension == "outcome_remedy"}
    assert "TAX-OUT-CLAIM-GRANTED" in outcomes
    assert "TAX-OUT-COMPENSATION" in outcomes


def test_single_label_enforced_for_procedural_stage():
    pilot = json.loads((ROOT / "datasets" / "synthetic" / "pilot_judgments.json").read_text(encoding="utf-8"))
    engine = ClassificationEngine()
    res = engine.classify_judgment(pilot[0], dry_run=True)
    stages = [c for c in res["classifications"] if c.classification_dimension == "procedural_stage"]
    assert len(stages) == 1
