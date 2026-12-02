"""Regression detection comparing candidate run metrics against baseline run."""

from __future__ import annotations

import json
import sqlite3
from typing import Any

from src.core.models import utc_now_iso
from src.database.repository import new_id


def compare_runs_for_regression(
    conn: sqlite3.Connection,
    baseline_run_id: str,
    candidate_run_id: str,
    max_allowed_drop: float = 0.03,
) -> dict[str, Any]:
    base_rows = conn.execute(
        "SELECT domain, metric_name, metric_value FROM evaluation_metrics WHERE evaluation_run_id = ?",
        (baseline_run_id,),
    ).fetchall()
    cand_rows = conn.execute(
        "SELECT domain, metric_name, metric_value FROM evaluation_metrics WHERE evaluation_run_id = ?",
        (candidate_run_id,),
    ).fetchall()

    base_map = {(r["domain"], r["metric_name"]): float(r["metric_value"]) for r in base_rows}
    cand_map = {(r["domain"], r["metric_name"]): float(r["metric_value"]) for r in cand_rows}

    regressions: list[dict[str, Any]] = []
    comparisons: list[dict[str, Any]] = []
    # Higher-is-better metrics vs lower-is-better error rates
    lower_is_better_tokens = ("error", "rate", "latency", "ece", "invalid", "orphan", "duplicate", "missing", "leak", "flagged")

    for key, bval in sorted(base_map.items()):
        if key not in cand_map:
            continue
        domain, metric = key
        # Exclude wall-clock / throughput / RSS jitter from deterministic quality regression checks
        if domain == "performance":
            continue
        cval = cand_map[key]
        delta = round(cval - bval, 4)
        is_lower_better = any(tok in metric for tok in lower_is_better_tokens) and metric not in (
            "appropriate_abstention_rate",
            "injection_neutralization_rate",
            "node_integrity_rate",
            "relationship_integrity_rate",
            "valid_document_rate",
        )
        regressed = (delta > max_allowed_drop) if is_lower_better else (delta < -max_allowed_drop)
        entry = {
            "domain": domain,
            "metric": metric,
            "baseline": bval,
            "candidate": cval,
            "delta": delta,
            "regressed": regressed,
        }
        comparisons.append(entry)
        if regressed:
            regressions.append(entry)

    passed = len(regressions) == 0
    reg_id = "REG-DEFAULT"
    conn.execute(
        """
        INSERT OR IGNORE INTO regression_tests (regression_test_id, name, domain, baseline_run_id, max_allowed_drop, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (reg_id, "Default Multi-Domain Regression Gate", "all", baseline_run_id, max_allowed_drop, utc_now_iso()),
    )
    conn.execute(
        """
        INSERT INTO test_executions (execution_id, regression_test_id, candidate_run_id, passed, delta_summary_json, executed_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (new_id("TEX"), reg_id, candidate_run_id, 1 if passed else 0, json.dumps(regressions), utc_now_iso()),
    )

    return {
        "baseline_run_id": baseline_run_id,
        "candidate_run_id": candidate_run_id,
        "max_allowed_drop": max_allowed_drop,
        "passed": passed,
        "regressions_count": len(regressions),
        "regressions": regressions,
        "comparisons": comparisons,
    }
