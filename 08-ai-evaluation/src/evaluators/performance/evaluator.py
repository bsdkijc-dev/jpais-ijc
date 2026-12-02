"""6.10 Performance & Resource Evaluator (CPU-first on Dell Precision 7540)."""

from __future__ import annotations

import resource
import time
from typing import Any, Callable

from src.core.models import DomainEvaluationResult
from src.evaluators.base import BaseEvaluator


class PerformanceEvaluator(BaseEvaluator):
    domain = "performance"

    def validate_input(self, data: Any) -> None:
        if not isinstance(data, dict):
            raise ValueError("PerformanceEvaluator expects a dict of execution measurements.")

    def evaluate(
        self,
        data: Any,
        source_reference: str = "local_execution",
        adapter_mode: str = "cpu_local",
        is_synthetic: bool = True,
    ) -> DomainEvaluationResult:
        self.validate_input(data)
        elapsed_ms = float(data.get("elapsed_ms", 0.0))
        records_processed = int(data.get("records_processed", 0))
        throughput = (records_processed / (elapsed_ms / 1000.0)) if elapsed_ms > 0 else 0.0
        max_rss_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0

        metrics = {
            "execution_time_ms": round(elapsed_ms, 3),
            "records_processed": float(records_processed),
            "throughput_records_per_sec": round(throughput, 2),
            "peak_memory_mb": round(max_rss_mb, 2),
            "gpu_required": 0.0,
        }
        return DomainEvaluationResult(
            domain=self.domain,
            is_synthetic=is_synthetic,
            metrics=metrics,
            details={"execution_mode": "CPU_FIRST", "gpu_optional": True},
            errors=[],
            provenance=self.make_provenance(metrics, source_reference, adapter_mode),
            summary=f"Processed {records_processed} records in {round(elapsed_ms, 2)} ms (peak RSS {round(max_rss_mb, 1)} MB, CPU-only).",
        )


def measure_callable(fn: Callable[[], Any]) -> tuple[Any, float]:
    t0 = time.perf_counter()
    res = fn()
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return res, elapsed_ms
