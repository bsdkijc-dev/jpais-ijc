"""6.7 Sovereign Legal Memory & Retrieval Evaluator."""

from __future__ import annotations

from typing import Any

import numpy as np

from src.core.models import DomainEvaluationResult, ErrorSeverity, EvaluationErrorItem
from src.evaluators.base import BaseEvaluator
from src.metrics.retrieval_metrics import compute_retrieval_suite


class RetrievalEvaluator(BaseEvaluator):
    domain = "retrieval"

    def validate_input(self, data: Any) -> None:
        if not isinstance(data, list):
            raise ValueError("RetrievalEvaluator expects a list of query evaluation records.")

    def evaluate(
        self,
        data: Any,
        source_reference: str = "synthetic_benchmark",
        adapter_mode: str = "sqlite_fts5_bm25",
        is_synthetic: bool = True,
    ) -> DomainEvaluationResult:
        self.validate_input(data)
        suite = compute_retrieval_suite(data, k=5)
        n = len(data)
        latencies = [float(r.get("latency_ms", 0.0)) for r in data]
        temporal_ok = sum(1 for r in data if r.get("temporal_valid", True))
        prov_ok = sum(1 for r in data if r.get("provenance_complete", True))
        errors: list[EvaluationErrorItem] = []

        for r in data:
            qid = r.get("query_id", "UNKNOWN")
            if not r.get("temporal_valid", True):
                errors.append(
                    EvaluationErrorItem(
                        category_code="RETRIEVAL_TEMPORAL_MISMATCH",
                        domain=self.domain,
                        severity=ErrorSeverity.HIGH,
                        message=f"Temporal mismatch in retrieval results for {qid}.",
                        record_id=qid,
                        source_reference=source_reference,
                    )
                )

        metrics = {
            **suite,
            "avg_latency_ms": round(float(np.mean(latencies)), 3) if latencies else 0.0,
            "temporal_correctness": round(temporal_ok / n, 4) if n else 1.0,
            "provenance_completeness": round(prov_ok / n, 4) if n else 1.0,
        }
        return DomainEvaluationResult(
            domain=self.domain,
            is_synthetic=is_synthetic,
            metrics=metrics,
            details={"note": "Retrieval relevance is distinct from legal correctness."},
            errors=errors,
            provenance=self.make_provenance(data, source_reference, adapter_mode),
            summary=f"Evaluated {n} retrieval queries: MRR={metrics['mrr']}, NDCG@5={metrics['ndcg_at_k']}, avg_latency={metrics['avg_latency_ms']}ms.",
        )
