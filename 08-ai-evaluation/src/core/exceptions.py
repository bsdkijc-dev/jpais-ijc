"""Domain-specific exceptions for JPAIS-IJC 08 AI Evaluation."""


class EvaluationError(Exception):
    """Base exception for evaluation framework errors."""


class GovernanceViolationError(EvaluationError):
    """Raised when an operation violates human governance or gold-standard rules."""


class PrivacyGateError(EvaluationError):
    """Raised when restricted or unscreened data attempts to cross a public boundary."""


class ProvenanceError(EvaluationError):
    """Raised when required SHA-256 or source provenance is missing or invalid."""


class DataLeakageError(EvaluationError):
    """Raised when dataset splitting would leak duplicate or grouped records."""
