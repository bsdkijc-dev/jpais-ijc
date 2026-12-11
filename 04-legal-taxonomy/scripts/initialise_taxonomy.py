#!/usr/bin/env python3
"""Initialise reproducible SQLite taxonomy database from version-controlled YAML files."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.db import init_db
from src.taxonomy_manager import TaxonomyManager


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialise JPAIS-IJC 04-legal-taxonomy SQLite DB.")
    parser.add_argument("--db", type=Path, default=BASE_DIR / "database" / "taxonomy.sqlite")
    parser.add_argument("--no-recreate", action="store_true", help="Do not recreate existing DB.")
    args = parser.parse_args()

    conn = init_db(args.db, recreate=not args.no_recreate)
    mgr = TaxonomyManager(conn)
    counts = mgr.load_repository_seed(BASE_DIR)
    print(f"Initialised {args.db}: {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
