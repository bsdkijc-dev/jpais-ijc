"""6.3 Legal Annotation Evaluator."""

from __future__ import annotations

from typing import Any

from src.core.models import DomainEvaluationResult, ErrorSeverity, EvaluationErrorItem
from src.evaluators.base import BaseEvaluator
from src.metrics.agreement_metrics import cohens_kappa
from src.metrics.classification_metrics import compute_classification_metrics


class AnnotationEvaluator(BaseEvaluator):
    domain = "annotation"

    def validate_input(self, data: Any) -> None:
        if not isinstance(data, list):
            raise ValueError("Annotation evaluator expects a list of annotation records.")

    def evaluate(
        self,
        data: Any,
        source_reference: str = "synthetic_benchmark",
        adapter_mode: str = "synthetic_placeholder",
        is_synthetic: bool = True,
    ) -> DomainEvaluationResult:
        self.validate_input(data)
        y_true = [r["gold_label"] for r in data]
        y_pred = [r["pred_label"] for r in data]
        cls_m = compute_classification_metrics(y_true, y_pred)

        r1 = [r["rater1"] for r in data if "rater1" in r and "rater2" in r]
        r2 = [r["rater2"] for r in data if "rater1" in r and "rater2" in r]
        kappa_res = cohens_kappa(r1, r2)

        n = len(data)
        unsupported = sum(1 for r in data if not r.get("supported_by_passage", True))
        unverified_ai_gold = sum(
            1 for r in data if r.get("is_ai_generated") and not r.get("human_verified") and r.get("attempted_promote_as_gold")
        )
        errors: list[EvaluationErrorItem] = []
        for r in data:
            rid = r.get("record_id", "UNKNOWN")
            if r["gold_label"] != r["pred_label"]:
                errors.append(
                    EvaluationErrorItem(
                        category_code="ANNOTATION_ROLE_CONFUSION",
                        domain=self.domain,
                        severity=ErrorSeverity.HIGH,
                        message=f"Role confusion on {rid}: gold={r['gold_label']}, pred={r['pred_label']}.",
                        record_id=rid,
                        source_reference=source_reference,
                    )
                )
            if not r.get("supported_by_passage", True):
                errors.append(
                    EvaluationErrorItem(
                        category_code="ANNOTATION_UNSUPPORTED_PROVISION",
                        domain=self.domain,
                        severity=ErrorSeverity.HIGH,
                        message=f"Annotation on {rid} is not supported by source passage.",
                        record_id=rid,
                        source_reference=source_reference,
                    )
                )
            if r.get("attempted_promote_as_gold") and not r.get("human_verified"):
                errors.append(
                    EvaluationErrorItem(
                        category_code="GOVERNANCE_UNVERIFIED_AI_GOLD",
                        domain=self.domain,
                        severity=ErrorSeverity.CRITICAL,
                        message=f"Blocked attempt to treat unverified AI annotation {rid} as gold truth.",
                        record_id=rid,
                        source_reference=source_reference,
                    )
                )

        metrics = {
            "annotation_accuracy": cls_m["accuracy"],
            "annotation_macro_f1": cls_m["macro_f1"],
            "annotation_micro_f1": cls_m["micro_f1"],
            "cohens_kappa": float(kappa_res["kappa"]),
            "unsupported_annotation_rate": round(unsupported / n, 4) if n else 0.0,
            "unverified_ai_promotion_attempts": float(unverified_ai_gold),
        }
        return DomainEvaluationResult(
            domain=self.domain,
            is_synthetic=is_synthetic,
            metrics=metrics,
            details={"kappa_warning": kappa_res.get("warning"), "observed_agreement": kappa_res.get("observed_agreement")},
            errors=errors,
            provenance=self.make_provenance(data, source_reference, adapter_mode),
            summary=f"Evaluated {n} annotations: macro_f1={metrics['annotation_macro_f1']}, kappa={metrics['cohens_kappa']}.",
        )
