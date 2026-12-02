"""Tests for confidence separation and structured explanation generation."""

from __future__ import annotations

import json
from pathlib import Path

from src.classification_engine import ClassificationEngine
from src.confidence_manager import ConfidenceManager

ROOT = Path(__file__).resolve().parent.parent


def test_19_confidence_handling():
    assert ConfidenceManager.confidence_type_for_method("RULE_BASED") == "RULE_CONFIDENCE"
    assert ConfidenceManager.confidence_type_for_method("ANNOTATION_ASSISTED") == "ANNOTATION_WEIGHT"
    assert ConfidenceManager.confidence_type_for_method("TEXT_ASSISTED") == "MODEL_ESTIMATE"
    assert ConfidenceManager.is_low_confidence(0.50) is True


def test_20_explanation_generation():
    pilot = json.loads((ROOT / "datasets" / "synthetic" / "pilot_judgments.json").read_text(encoding="utf-8"))
    engine = ClassificationEngine()
    res = engine.classify_judgment(pilot[0], dry_run=True)
    assert len(res["explanations"]) == len(res["classifications"])
    exp = res["explanations"][0]
    rendered = exp.format_human_readable()
    assert "Proposed classification:" in rendered
    assert "Status:" in rendered
    assert any("decision support only" in lim for lim in exp.known_limitations)
