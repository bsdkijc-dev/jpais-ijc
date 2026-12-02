"""Base evaluator interface ensuring validation, metrics, errors, provenance, and summaries."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from src.core.hashing import sha256_json
from src.core.models import DomainEvaluationResult
from src.core.provenance import build_provenance_record


class BaseEvaluator(ABC):
    domain: str = "base"

    @abstractmethod
    def validate_input(self, data: Any) -> None:
        """Validate input payload before evaluation."""

    @abstractmethod
    def evaluate(
        self,
        data: Any,
        source_reference: str = "synthetic_benchmark",
        adapter_mode: str = "synthetic_placeholder",
        is_synthetic: bool = True,
    ) -> DomainEvaluationResult:
        """Execute domain evaluation and return structured DomainEvaluationResult."""

    def make_provenance(self, data: Any, source_reference: str, adapter_mode: str) -> dict[str, Any]:
        return build_provenance_record(
            source_reference=source_reference,
            source_hash=sha256_json(data),
            adapter_mode=adapter_mode,
        )
