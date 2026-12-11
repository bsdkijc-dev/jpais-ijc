#!/usr/bin/env python3
"""Generate all markdown inventory, validation, mapping, source, and review reports."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.db import get_connection
from src.reporting import generate_all_reports


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate JPAIS-IJC 04-legal-taxonomy reports.")
    parser.add_argument("--db", type=Path, default=BASE_DIR / "database" / "taxonomy.sqlite")
    parser.add_argument("--out-dir", type=Path, default=BASE_DIR / "reports")
    args = parser.parse_args()

    conn = get_connection(args.db)
    paths = generate_all_reports(conn, args.out_dir)
    for k, p in paths.items():
        print(f"Generated {k}: {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
