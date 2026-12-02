"""Confidence management keeping automated scores strictly separate from human review."""

from __future__ import annotations

from src.models import ClassificationMethod, ConfidenceType


class ConfidenceManager:
    """Assigns confidence types and calibrates automated scores without implying human verification."""

    @staticmethod
    def confidence_type_for_method(method: str) -> str:
        if method == ClassificationMethod.RULE_BASED.value:
            return ConfidenceType.RULE_CONFIDENCE.value
        if method == ClassificationMethod.ANNOTATION_ASSISTED.value:
            return ConfidenceType.ANNOTATION_WEIGHT.value
        return ConfidenceType.MODEL_ESTIMATE.value

    @staticmethod
    def is_low_confidence(score: float | None, threshold: float = 0.65) -> bool:
        if score is None:
            return True
        return score < threshold
