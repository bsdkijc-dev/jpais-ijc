#!/usr/bin/env python3
"""Generate integrated JSON scorecard and all 18 Markdown evaluation reports."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.database.connection import transaction
from src.reporting.generator import generate_all_reports

if __name__ == "__main__":
    with transaction() as conn:
        row = conn.execute(
            "SELECT evaluation_run_id FROM evaluation_runs ORDER BY execution_timestamp DESC LIMIT 1"
        ).fetchone()
        if not row:
            raise SystemExit("No evaluation runs found.")
        res = generate_all_reports(conn, row["evaluation_run_id"])
        print(json.dumps({"scorecard_path": res["scorecard_path"], "report_count": res["report_count"]}, indent=2))
