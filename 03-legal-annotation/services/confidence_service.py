"""Field-level confidence scoring, engineering scale mapping, and low-confidence escalation."""

from __future__ import annotations

from typing import Any


def classify_confidence_level(score: float) -> str:
    if not (0.0 <= score <= 1.0):
        raise ValueError(f"Confidence score {score} must be between 0.0 and 1.0.")
    if score >= 0.95:
        return "STRONG"
    if score >= 0.80:
        return "HIGH"
    if score >= 0.60:
        return "MODERATE"
    if score >= 0.30:
        return "WEAK"
    return "VERY_WEAK"


def assess_confidence(
    *,
    base_score: float,
    basis: str,
    ocr_status: str = "NATIVE_TEXT",
    has_coordinates: bool = True,
) -> dict[str, Any]:
    if not (0.0 <= base_score <= 1.0):
        raise ValueError(f"Confidence score {base_score} must be between 0.0 and 1.0.")

    adjusted = base_score
    notes = [basis]
    if ocr_status == "OCR_DERIVED":
        adjusted = max(0.0, round(adjusted - 0.10, 4))
        notes.append("OCR penalty (-0.10)")
    if not has_coordinates:
        adjusted = max(0.0, round(adjusted - 0.05, 4))
        notes.append("Missing page/paragraph coordinates (-0.05)")

    level = classify_confidence_level(adjusted)
    requires_escalation = adjusted < 0.60
    return {
        "confidence": round(adjusted, 4),
        "confidence_level": level,
        "confidence_basis": "; ".join(notes),
        "requires_escalation": requires_escalation,
        "escalation_reason": "LOW_CONFIDENCE" if requires_escalation else None,
        "is_legal_correctness": False,
    }
