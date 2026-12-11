#!/usr/bin/env python3
"""Import legacy mapping proposals (defaults to --dry-run)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.db import get_connection
from src.legacy_mapper import LegacyMapper


def main() -> int:
    parser = argparse.ArgumentParser(description="Import legacy mapping YAML (dry-run by default).")
    parser.add_argument(
        "--file",
        type=Path,
        default=BASE_DIR / "mappings" / "legacy-mappings" / "proposed_legacy_mappings.yaml",
    )
    parser.add_argument("--db", type=Path, default=BASE_DIR / "database" / "taxonomy.sqlite")
    parser.add_argument("--apply", action="store_true", help="Actually write mappings to SQLite.")
    parser.add_argument("--dry-run", action="store_true", help="Explicitly run in dry-run mode (default).")
    args = parser.parse_args()

    dry_run = not args.apply
    conn = get_connection(args.db)
    mapper = LegacyMapper(conn)
    res = mapper.import_mappings_file(args.file, dry_run=dry_run)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
