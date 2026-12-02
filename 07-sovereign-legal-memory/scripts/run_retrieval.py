#!/usr/bin/env python3
"""Runs an end-to-end Sovereign Legal Memory retrieval query from the CLI."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.memory_manager import MemoryManager
from src.retrieval_orchestrator import RetrievalOrchestrator


def main() -> None:
    parser = argparse.ArgumentParser(description="Run JPAIS-IJC Sovereign Legal Memory retrieval.")
    parser.add_argument("--query", required=True, help="Legal research query (Indonesian or English)")
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    db_path = ROOT / "database" / "sqlite" / "legal_memory.db"
    mgr = MemoryManager(db_path)
    orch = RetrievalOrchestrator(mgr)
    result = orch.retrieve(args.query, top_k=args.top_k)
    mgr.close()
    print(json.dumps({
        "retrieval_id": result["retrieval_id"],
        "query": result["query"],
        "intent": result["interpretation"]["intent"],
        "verification_status": result["verification_status"],
        "latency_ms": result["latency_ms"],
        "supporting_passages": result["supporting_passages"],
        "retrieval_paths_count": len(result["retrieval_paths"]),
        "citation_validation": result["answer_record"]["citation_validation"],
        "limitations": result["limitations"],
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
