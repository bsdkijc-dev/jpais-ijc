#!/usr/bin/env python3
"""Builds FTS5 and local semantic TF-IDF indexes."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.memory_manager import MemoryManager
from src.semantic_retriever import SemanticRetriever


def main() -> None:
    db_path = ROOT / "database" / "sqlite" / "legal_memory.db"
    mgr = MemoryManager(db_path)
    fts_count = mgr.rebuild_fts_index()
    sem = SemanticRetriever(mgr)
    sem_count = sem.build_index()
    mgr.close()
    print(f"Indexed {fts_count} FTS5 records and {sem_count} semantic vectors.")


if __name__ == "__main__":
    main()
