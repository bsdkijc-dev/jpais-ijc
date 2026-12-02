"""Command-line interface for running JPAIS-IJC evaluations locally."""

from __future__ import annotations

import argparse
import json

from src.benchmarks.runner import run_synthetic_benchmark_suite
from src.database.connection import transaction
from src.database.migrations import initialise_database
from src.datasets.synthetic_generator import write_synthetic_benchmark_files
from src.reporting.generator import generate_all_reports


def main() -> None:
    parser = argparse.ArgumentParser(description="JPAIS-IJC 08 AI Evaluation CLI")
    parser.add_argument("command", choices=["init-db", "gen-synth", "run-eval", "report"], help="Action to execute")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args()

    if args.command == "init-db":
        applied = initialise_database()
        print(json.dumps({"status": "ok", "applied_migrations": applied}))
    elif args.command == "gen-synth":
        res = write_synthetic_benchmark_files()
        print(json.dumps(res, indent=2))
    elif args.command == "run-eval":
        res = run_synthetic_benchmark_suite(random_seed=args.seed)
        print(json.dumps({"evaluation_run_id": res["evaluation_run_id"], "run_status": res["run_status"]}, indent=2))
    elif args.command == "report":
        with transaction() as conn:
            row = conn.execute("SELECT evaluation_run_id FROM evaluation_runs ORDER BY execution_timestamp DESC LIMIT 1").fetchone()
            if not row:
                raise SystemExit("No evaluation runs found in database.")
            rep = generate_all_reports(conn, row["evaluation_run_id"])
            print(json.dumps({"scorecard_path": rep["scorecard_path"], "report_count": rep["report_count"]}, indent=2))


if __name__ == "__main__":
    main()
