#!/usr/bin/env python3
"""Evaluates all retrieval channels against synthetic human-reviewed qrels."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.evaluator import RetrievalEvaluator
from src.memory_manager import MemoryManager
from src.retrieval_orchestrator import RetrievalOrchestrator


def main() -> None:
    db_path = ROOT / "database" / "sqlite" / "legal_memory.db"
    qrels_path = ROOT / "datasets" / "synthetic" / "eval_qrels.json"
    duckdb_path = ROOT / "database" / "duckdb" / "eval_analytics.duckdb"

    mgr = MemoryManager(db_path)
    orch = RetrievalOrchestrator(mgr)
    ev = RetrievalEvaluator(orch)
    results = ev.run_benchmark_suite(qrels_path, duckdb_path=duckdb_path)
    mgr.close()
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
