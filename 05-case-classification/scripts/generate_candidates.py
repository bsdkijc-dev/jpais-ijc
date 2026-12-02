#!/usr/bin/env python3
"""Generate and persist classification candidates into SQLite."""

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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(ROOT / "datasets" / "synthetic" / "pilot_judgments.json"))
    args = parser.parse_args()

    db = ClassificationDatabase(ROOT / "database" / "classification.sqlite")
    db.initialise()
    engine = ClassificationEngine(db=db)

    raw_items = json.loads(Path(args.input).read_text(encoding="utf-8"))
    total = 0
    for raw in raw_items:
        res = engine.classify_judgment(adapt_judgment_payload(raw), dry_run=False)
        total += len(res["classifications"])
    print(f"Persisted {total} classification candidates across {len(raw_items)} judgments.")


if __name__ == "__main__":
    main()
