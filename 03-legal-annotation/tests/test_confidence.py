"""Tests 17, 18: confidence range validation and low-confidence review escalation."""

from __future__ import annotations

import pytest

from services.confidence_service import assess_confidence, classify_confidence_level


def test_confidence_range_validation() -> None:
    assert classify_confidence_level(0.96) == "STRONG"
    assert classify_confidence_level(0.85) == "HIGH"
    assert classify_confidence_level(0.65) == "MODERATE"
    assert classify_confidence_level(0.45) == "WEAK"
    assert classify_confidence_level(0.15) == "VERY_WEAK"

    with pytest.raises(ValueError):
        assess_confidence(base_score=1.25, basis="Invalid out of range")
    with pytest.raises(ValueError):
        assess_confidence(base_score=-0.1, basis="Invalid negative")


def test_low_confidence_review_escalation() -> None:
    res = assess_confidence(
        base_score=0.58,
        basis="Ambiguous statutory cue",
        ocr_status="OCR_DERIVED",
        has_coordinates=False,
    )
    assert res["confidence"] < 0.60
    assert res["requires_escalation"] is True
    assert res["escalation_reason"] == "LOW_CONFIDENCE"
    assert res["is_legal_correctness"] is False
