"""6.2 Metadata Extraction Evaluator."""

from __future__ import annotations

from typing import Any

from src.core.models import DomainEvaluationResult, ErrorSeverity, EvaluationErrorItem
from src.evaluators.base import BaseEvaluator
from src.metrics.extraction_metrics import compute_field_extraction_metrics

METADATA_FIELDS = ["court_name", "court_level", "jurisdiction", "case_number", "case_type", "judgment_date"]


class MetadataEvaluator(BaseEvaluator):
    domain = "metadata"

    def validate_input(self, data: Any) -> None:
        if not isinstance(data, list):
            raise ValueError("Metadata evaluator expects a list of {gold, pred} records.")

    def evaluate(
        self,
        data: Any,
        source_reference: str = "synthetic_benchmark",
        adapter_mode: str = "synthetic_placeholder",
        is_synthetic: bool = True,
    ) -> DomainEvaluationResult:
        self.validate_input(data)
        golds = [r["gold"] for r in data]
        preds = [r["pred"] for r in data]
        base_metrics = compute_field_extraction_metrics(golds, preds, METADATA_FIELDS)

        prov_ok = sum(1 for p in preds if p.get("provenance_source"))
        norm_ok = sum(1 for g, p in zip(golds, preds) if g.get("case_number") == p.get("case_number"))
        errors: list[EvaluationErrorItem] = []
        for rec in data:
            rid = rec.get("record_id", "UNKNOWN")
            g, p = rec["gold"], rec["pred"]
            for f in METADATA_FIELDS:
                if g.get(f) != p.get(f):
                    errors.append(
                        EvaluationErrorItem(
                            category_code="METADATA_FIELD_MISMATCH",
                            domain=self.domain,
                            severity=ErrorSeverity.MEDIUM,
                            message=f"Field '{f}' mismatch on {rid}: expected {g.get(f)!r}, got {p.get(f)!r}.",
                            record_id=rid,
                            source_reference=source_reference,
                        )
                    )

        n = len(data)
        metrics = {
            **base_metrics,
            "normalisation_accuracy": round(norm_ok / n, 4) if n else 0.0,
            "provenance_coverage": round(prov_ok / n, 4) if n else 0.0,
        }
        return DomainEvaluationResult(
            domain=self.domain,
            is_synthetic=is_synthetic,
            metrics=metrics,
            details={"evaluated_fields": METADATA_FIELDS, "raw_values_preserved": True},
            errors=errors,
            provenance=self.make_provenance(data, source_reference, adapter_mode),
            summary=f"Evaluated {n} metadata records: exact-match={metrics['exact_match_accuracy']}, field_f1={metrics['field_f1']}.",
        )
