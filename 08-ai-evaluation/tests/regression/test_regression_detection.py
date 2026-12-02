"""Regression detection tests."""

from __future__ import annotations

from src.analysis.regression import compare_runs_for_regression
from src.benchmarks.runner import run_synthetic_benchmark_suite
from src.database.connection import transaction


def test_identical_runs_pass_regression(temp_db):
    r1 = run_synthetic_benchmark_suite(db_path=temp_db)
    r2 = run_synthetic_benchmark_suite(db_path=temp_db)
    with transaction(temp_db) as conn:
        comp = compare_runs_for_regression(conn, r1["evaluation_run_id"], r2["evaluation_run_id"], max_allowed_drop=0.03)
    assert comp["passed"] is True
    assert comp["regressions_count"] == 0


def test_metric_drop_triggers_regression(temp_db):
    r1 = run_synthetic_benchmark_suite(db_path=temp_db)
    r2 = run_synthetic_benchmark_suite(db_path=temp_db)
    with transaction(temp_db) as conn:
        conn.execute(
            "UPDATE evaluation_metrics SET metric_value = 0.10 WHERE evaluation_run_id = ? AND domain = 'classification' AND metric_name = 'macro_f1'",
            (r2["evaluation_run_id"],),
        )
        comp = compare_runs_for_regression(conn, r1["evaluation_run_id"], r2["evaluation_run_id"], max_allowed_drop=0.03)
    assert comp["passed"] is False
    assert any(x["metric"] == "macro_f1" for x in comp["regressions"])


def test_error_rate_spike_triggers_regression(temp_db):
    r1 = run_synthetic_benchmark_suite(db_path=temp_db)
    r2 = run_synthetic_benchmark_suite(db_path=temp_db)
    with transaction(temp_db) as conn:
        conn.execute(
            "UPDATE evaluation_metrics SET metric_value = 0.90 WHERE evaluation_run_id = ? AND domain = 'metadata' AND metric_name = 'missing_field_rate'",
            (r2["evaluation_run_id"],),
        )
        comp = compare_runs_for_regression(conn, r1["evaluation_run_id"], r2["evaluation_run_id"], max_allowed_drop=0.03)
    assert comp["passed"] is False
    assert any(x["metric"] == "missing_field_rate" for x in comp["regressions"])


def test_regression_execution_persisted_in_db(temp_db):
    r1 = run_synthetic_benchmark_suite(db_path=temp_db)
    with transaction(temp_db) as conn:
        compare_runs_for_regression(conn, r1["evaluation_run_id"], r1["evaluation_run_id"])
        cnt = conn.execute("SELECT COUNT(*) FROM test_executions").fetchone()[0]
    assert cnt == 1
