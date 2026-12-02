#!/usr/bin/env python3
"""Initialise the SQLite operational database for 05-case-classification."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.database import ClassificationDatabase


def main() -> None:
    db_path = ROOT / "database" / "classification.sqlite"
    db = ClassificationDatabase(db_path)
    db.initialise()
    tables = db.list_tables()
    print(f"Initialised SQLite database at {db_path} with {len(tables)} tables:")
    for t in tables:
        print(f"  - {t}")


if __name__ == "__main__":
    main()
