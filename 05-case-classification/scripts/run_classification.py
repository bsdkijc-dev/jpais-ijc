#!/usr/bin/env python3
"""Run multi-dimensional classification on a JSON corpus (defaults to --dry-run)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from interfaces.upstream_compatibility import adapt_judgment_payload
from src.classification_engine import ClassificationEngine
from src.database import ClassificationDatabase
from src.taxonomy_resolver import TaxonomyResolver


def load_inputs(input_path: Path) -> list:
    if input_path.is_dir():
        items = []
        for p in sorted(input_path.glob("*.json")):
            data = json.loads(p.read_text(encoding="utf-8"))
            items.extend(data if isinstance(data, list) else [data])
        return items
    data = json.loads(input_path.read_text(encoding="utf-8"))
    return data if isinstance(data, list) else [data]


def main() -> None:
    parser = argparse.ArgumentParser(description="Run JPAIS-IJC 05-case-classification.")
    parser.add_argument("--input", default=str(ROOT / "datasets" / "synthetic" / "pilot_judgments.json"))
    parser.add_argument("--taxonomy-path", default=None, help="Optional path to Agent 005 taxonomy.json.")
    parser.add_argument("--dry-run", action="store_true", default=False, help="Do not persist to SQLite.")
    parser.add_argument("--persist", action="store_true", default=False, help="Persist results to SQLite.")
    args = parser.parse_args()

    dry_run = True if args.dry_run or not args.persist else False
    db = None if dry_run else ClassificationDatabase(ROOT / "database" / "classification.sqlite")
    if db is not None:
        db.initialise()

    taxonomy = TaxonomyResolver(external_taxonomy_path=args.taxonomy_path, auto_discover=True)
    engine = ClassificationEngine(db=db, taxonomy=taxonomy)
    raw_items = load_inputs(Path(args.input))
    total_cls = 0
    for raw in raw_items:
        j = adapt_judgment_payload(raw)
        res = engine.classify_judgment(j, dry_run=dry_run)
        total_cls += len(res["classifications"])

    print(
        f"Processed {len(raw_items)} judgments -> {total_cls} classification records "
        f"(dry_run={dry_run}, agent_005_connected={taxonomy.agent_005_connected})."
    )


if __name__ == "__main__":
    main()
