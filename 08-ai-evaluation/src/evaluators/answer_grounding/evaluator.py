"""6.8 Legal Answer Grounding Evaluator (active when answer-generation interface exists or synthetic suite is run)."""

from __future__ import annotations

from typing import Any

from src.core.models import DomainEvaluationResult, ErrorSeverity, EvaluationErrorItem
from src.evaluators.base import BaseEvaluator
from src.metrics.grounding_metrics import compute_grounding_metrics


class AnswerGroundingEvaluator(BaseEvaluator):
    domain = "answer_grounding"

    def validate_input(self, data: Any) -> None:
        if not isinstance(data, list):
            raise ValueError("AnswerGroundingEvaluator expects a list of claim records.")

    def evaluate(
        self,
        data: Any,
        source_reference: str = "synthetic_benchmark",
        adapter_mode: str = "synthetic_placeholder",
        is_synthetic: bool = True,
        answer_generator_available: bool = True,
    ) -> DomainEvaluationResult:
        if not answer_generator_available:
            return DomainEvaluationResult(
                domain=self.domain,
                is_synthetic=is_synthetic,
                metrics={},
                details={"interface_status": "INTERFACE_ABSENT"},
                errors=[],
                provenance=self.make_provenance([], source_reference, adapter_mode),
                summary="Answer-generation interface not present in live repository; live grounding skipped.",
                status="NOT_RUN",
            )

        self.validate_input(data)
        metrics = compute_grounding_metrics(data)
        errors: list[EvaluationErrorItem] = []
        for c in data:
            cid = c.get("claim_id", "UNKNOWN")
            if c.get("cited_source_id") and not c.get("citation_valid"):
                errors.append(
                    EvaluationErrorItem(
                        category_code="GROUNDING_WRONG_CITATION",
                        domain=self.domain,
                        severity=ErrorSeverity.HIGH,
                        message=f"Claim {cid} cites invalid/wrong passage {c.get('cited_source_id')}.",
                        record_id=cid,
                        source_reference=source_reference,
                    )
                )
            elif not c.get("supported_by_source") and not c.get("abstained"):
                errors.append(
                    EvaluationErrorItem(
                        category_code="GROUNDING_UNSUPPORTED_CLAIM",
                        domain=self.domain,
                        severity=ErrorSeverity.CRITICAL,
                        message=f"Claim {cid} lacks source support and did not abstain.",
                        record_id=cid,
                        source_reference=source_reference,
                    )
                )

        return DomainEvaluationResult(
            domain=self.domain,
            is_synthetic=is_synthetic,
            metrics=metrics,
            details={"note": "Automated entailment/support checks do not establish legal correctness."},
            errors=errors,
            provenance=self.make_provenance(data, source_reference, adapter_mode),
            summary=f"Evaluated {len(data)} claims: citation_precision={metrics['citation_precision']}, abstention={metrics['appropriate_abstention_rate']}.",
        )
