#!/usr/bin/env python3
"""Initialises SQLite operational memory and seeds the synthetic demonstration dataset."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.memory_manager import MemoryManager


def main() -> None:
    db_path = ROOT / "database" / "sqlite" / "legal_memory.db"
    bundle_path = ROOT / "datasets" / "synthetic" / "synthetic_legal_memory.json"
    mgr = MemoryManager(db_path)
    mgr.initialise_schema()
    counts = mgr.ingest_synthetic_bundle(bundle_path)
    mgr.close()
    print(f"Initialised {db_path}: {counts}")


if __name__ == "__main__":
    main()
