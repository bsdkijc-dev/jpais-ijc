#!/usr/bin/env python3
"""Execute reproducible synthetic benchmark evaluation run."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.benchmarks.runner import run_synthetic_benchmark_suite

if __name__ == "__main__":
    res = run_synthetic_benchmark_suite()
    print(
        json.dumps(
            {
                "evaluation_run_id": res["evaluation_run_id"],
                "run_status": res["run_status"],
                "configuration_hash": res["configuration_hash"],
                "domains_evaluated": len(res["domain_results"]),
                "is_synthetic": res["is_synthetic"],
            },
            indent=2,
        )
    )
