#!/usr/bin/env python3
"""Validates operational memory integrity, hashes, provenance, and broken references."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.memory_manager import MemoryManager
from src.memory_validator import MemoryValidator


def main() -> None:
    db_path = ROOT / "database" / "sqlite" / "legal_memory.db"
    mgr = MemoryManager(db_path)
    val = MemoryValidator(mgr).validate_all()
    mgr.close()
    print(json.dumps(val, indent=2))
    if not val["passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
