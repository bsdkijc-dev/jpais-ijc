#!/usr/bin/env python3
"""Run all taxonomy validation checks and report errors/warnings."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.db import get_connection
from src.reporting import run_all_validations


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate JPAIS-IJC 04-legal-taxonomy.")
    parser.add_argument("--db", type=Path, default=BASE_DIR / "database" / "taxonomy.sqlite")
    args = parser.parse_args()

    conn = get_connection(args.db)
    issues = run_all_validations(conn, persist=True)
    errors = [i for i in issues if i.severity == "ERROR"]
    warnings = [i for i in issues if i.severity == "WARNING"]
    print(f"Validation complete: {len(errors)} errors, {len(warnings)} warnings.")
    for e in errors:
        print(f"[ERROR] {e.validator}/{e.code} ({e.concept_id}): {e.message}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
