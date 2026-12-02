#!/usr/bin/env python3
"""Import the synthetic MVP dataset (defaults to dry-run mode)."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.graph_manager import create_graph_backend
from src.ingestion_pipeline import ingest_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description="Import synthetic MVP graph dataset.")
    parser.add_argument("--dataset", default="datasets/synthetic/synthetic_graph_mvp.json")
    parser.add_argument("--backend", choices=["sqlite", "neo4j"], default="sqlite")
    parser.add_argument("--sqlite-path", default="database/sqlite/jpais_graph.db")
    parser.add_argument("--dry-run", action="store_true", default=True, help="Validate without persisting (default).")
    parser.add_argument("--execute", action="store_true", help="Persist changes to database.")
    args = parser.parse_args()

    dry_run = not args.execute
    backend = create_graph_backend(args.backend, args.sqlite_path)
    result = ingest_dataset(backend, args.dataset, manifest_id="MANIFEST-SYNTHETIC-MVP-001", dry_run=dry_run)
    backend.close()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
