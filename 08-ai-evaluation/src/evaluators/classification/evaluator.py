"""6.5 Case Classification Evaluator."""

from __future__ import annotations

from typing import Any

from src.core.models import DomainEvaluationResult, ErrorSeverity, EvaluationErrorItem
from src.evaluators.base import BaseEvaluator
from src.metrics.classification_metrics import compute_classification_metrics, compute_multilabel_metrics


class ClassificationEvaluator(BaseEvaluator):
    domain = "classification"

    def validate_input(self, data: Any) -> None:
        if not isinstance(data, list):
            raise ValueError("Classification evaluator expects a list of classification records.")

    def evaluate(
        self,
        data: Any,
        source_reference: str = "synthetic_benchmark",
        adapter_mode: str = "synthetic_placeholder",
        is_synthetic: bool = True,
    ) -> DomainEvaluationResult:
        self.validate_input(data)
        y_true = [r["y_true"] for r in data]
        y_pred = [r["y_pred"] for r in data]
        y_prob = [float(r.get("y_prob", 1.0)) for r in data]
        single_m = compute_classification_metrics(y_true, y_pred, y_prob=y_prob)

        ml_true = [set(r.get("multilabel_true", [])) for r in data]
        ml_pred = [set(r.get("multilabel_pred", [])) for r in data]
        multi_m = compute_multilabel_metrics(ml_true, ml_pred)

        errors: list[EvaluationErrorItem] = []
        for r in data:
            if r["y_true"] != r["y_pred"]:
                errors.append(
                    EvaluationErrorItem(
                        category_code="CLASSIFICATION_MISCLASSIFICATION",
                        domain=self.domain,
                        severity=ErrorSeverity.MEDIUM,
                        message=f"Misclassification on {r.get('record_id')}: true={r['y_true']}, pred={r['y_pred']}.",
                        record_id=r.get("record_id"),
                        source_reference=source_reference,
                    )
                )

        metrics = {
            "accuracy": single_m["accuracy"],
            "macro_f1": single_m["macro_f1"],
            "micro_f1": single_m["micro_f1"],
            "weighted_f1": single_m["weighted_f1"],
            "imbalance_ratio": single_m["imbalance_ratio"],
            "ece": single_m.get("ece", 0.0),
            **multi_m,
        }
        return DomainEvaluationResult(
            domain=self.domain,
            is_synthetic=is_synthetic,
            metrics=metrics,
            details={
                "per_class": single_m["per_class"],
                "confusion_matrix": single_m["confusion_matrix"],
                "governance_note": "Classification frequencies do not measure judicial quality, bias, or competence.",
            },
            errors=errors,
            provenance=self.make_provenance(data, source_reference, adapter_mode),
            summary=f"Evaluated {len(data)} classification cases: macro_f1={metrics['macro_f1']}, multilabel_f1={metrics['multilabel_f1']}.",
        )
