#!/usr/bin/env python3
"""Generates all Markdown audit, quality, provenance, temporal, and readiness reports."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.evaluator import RetrievalEvaluator
from src.memory_manager import MemoryManager
from src.reporting import generate_all_reports
from src.retrieval_orchestrator import RetrievalOrchestrator


def main() -> None:
    db_path = ROOT / "database" / "sqlite" / "legal_memory.db"
    qrels_path = ROOT / "datasets" / "synthetic" / "eval_qrels.json"
    duckdb_path = ROOT / "database" / "duckdb" / "eval_analytics.duckdb"
    reports_dir = ROOT / "reports"

    mgr = MemoryManager(db_path)
    orch = RetrievalOrchestrator(mgr)
    eval_results = RetrievalEvaluator(orch).run_benchmark_suite(qrels_path, duckdb_path=duckdb_path)
    written = generate_all_reports(reports_dir, mgr, eval_results)
    mgr.close()
    print(f"Generated {len(written)} reports in {reports_dir}")


if __name__ == "__main__":
    main()
