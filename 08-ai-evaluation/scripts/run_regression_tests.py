#!/usr/bin/env python3
"""Run regression comparison between the latest two runs (or baseline vs itself)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.analysis.regression import compare_runs_for_regression
from src.database.connection import transaction

if __name__ == "__main__":
    with transaction() as conn:
        rows = conn.execute(
            "SELECT evaluation_run_id FROM evaluation_runs ORDER BY execution_timestamp DESC LIMIT 2"
        ).fetchall()
        if not rows:
            raise SystemExit("No evaluation runs found. Run scripts/run_evaluation.py first.")
        cand_id = rows[0]["evaluation_run_id"]
        base_id = rows[1]["evaluation_run_id"] if len(rows) > 1 else cand_id
        res = compare_runs_for_regression(conn, base_id, cand_id)
        print(json.dumps({k: res[k] for k in ("baseline_run_id", "candidate_run_id", "passed", "regressions_count")}, indent=2))
