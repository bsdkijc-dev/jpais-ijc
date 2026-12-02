"""6.4 Legal Taxonomy Evaluator."""

from __future__ import annotations

from typing import Any

from src.core.models import DomainEvaluationResult, ErrorSeverity, EvaluationErrorItem
from src.evaluators.base import BaseEvaluator


class TaxonomyEvaluator(BaseEvaluator):
    domain = "taxonomy"

    def validate_input(self, data: Any) -> None:
        if not isinstance(data, list):
            raise ValueError("Taxonomy evaluator expects a list of taxonomy mapping records.")

    def evaluate(
        self,
        data: Any,
        source_reference: str = "synthetic_benchmark",
        adapter_mode: str = "synthetic_placeholder",
        is_synthetic: bool = True,
    ) -> DomainEvaluationResult:
        self.validate_input(data)
        n = len(data)
        exact_ok = sum(1 for r in data if r.get("gold_concept") == r.get("pred_concept"))
        hier_ok = sum(1 for r in data if r.get("parent_valid", True))
        orphans = sum(1 for r in data if r.get("is_orphan", False))
        deprecated_used = sum(1 for r in data if r.get("deprecated", False))
        invalid_type = sum(
            1
            for r in data
            if r.get("mapping_type") == "RELATED_ONLY" and r.get("declared_mapping_type") == "EXACT_MATCH"
        )
        errors: list[EvaluationErrorItem] = []

        for r in data:
            rid = r.get("record_id", "UNKNOWN")
            if r.get("mapping_type") == "RELATED_ONLY" and r.get("declared_mapping_type") == "EXACT_MATCH":
                errors.append(
                    EvaluationErrorItem(
                        category_code="TAXONOMY_RELATED_CONFLATED_WITH_EXACT",
                        domain=self.domain,
                        severity=ErrorSeverity.HIGH,
                        message=f"RELATED_ONLY illegally promoted to EXACT_MATCH on {rid}.",
                        record_id=rid,
                        source_reference=source_reference,
                    )
                )
            if r.get("deprecated"):
                errors.append(
                    EvaluationErrorItem(
                        category_code="TAXONOMY_DEPRECATED_CONCEPT",
                        domain=self.domain,
                        severity=ErrorSeverity.MEDIUM,
                        message=f"Deprecated concept used on {rid}: {r.get('pred_concept')}.",
                        record_id=rid,
                        source_reference=source_reference,
                    )
                )

        metrics = {
            "concept_mapping_precision": round(exact_ok / n, 4) if n else 0.0,
            "hierarchical_consistency": round(hier_ok / n, 4) if n else 0.0,
            "orphan_concept_rate": round(orphans / n, 4) if n else 0.0,
            "deprecated_concept_rate": round(deprecated_used / n, 4) if n else 0.0,
            "invalid_mapping_promotion_count": float(invalid_type),
        }
        return DomainEvaluationResult(
            domain=self.domain,
            is_synthetic=is_synthetic,
            metrics=metrics,
            errors=errors,
            provenance=self.make_provenance(data, source_reference, adapter_mode),
            summary=f"Evaluated {n} taxonomy mappings: precision={metrics['concept_mapping_precision']}, hierarchy={metrics['hierarchical_consistency']}.",
        )
