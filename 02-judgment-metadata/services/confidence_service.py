"""Advisory field-level confidence scoring service.

Engineering convention only (not institutional standard; PENDING_GOVERNANCE_APPROVAL).
A score of 1.00 does NOT constitute human verification.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ConfidenceAssessment:
    score: float
    band_label: str
    meaning: str
    reason: str
    is_human_verified: bool = False  # Always False for automated confidence scores


def classify_confidence_band(score: float, reason: str) -> ConfidenceAssessment:
    if not (0.0 <= score <= 1.0):
        raise ValueError(f"Confidence score must be in [0.0, 1.0], got {score}")
    if not reason or not reason.strip():
        raise ValueError("A non-empty reason must be recorded for every confidence score")

    if score >= 0.95:
        band, meaning = "0.95-1.00", "Clear source evidence and deterministic extraction"
    elif score >= 0.80:
        band, meaning = "0.80-0.94", "Strong extraction with minor uncertainty"
    elif score >= 0.60:
        band, meaning = "0.60-0.79", "Partial or ambiguous extraction"
    elif score >= 0.30:
        band, meaning = "0.30-0.59", "Weak evidence"
    else:
        band, meaning = "0.00-0.29", "Unreliable or unavailable"

    return ConfidenceAssessment(
        score=round(score, 4),
        band_label=band,
        meaning=meaning,
        reason=reason.strip(),
        is_human_verified=False,
    )
