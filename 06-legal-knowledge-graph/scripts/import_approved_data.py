#!/usr/bin/env python3
"""Import an approved dataset manifest (defaults to dry-run; requires APPROVED manifest)."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.graph_manager import create_graph_backend
from src.ingestion_pipeline import ingest_dataset, validate_manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Import approved dataset via manifest.")
    parser.add_argument("--manifest", required=True, help="Path to YAML manifest.")
    parser.add_argument("--backend", choices=["sqlite", "neo4j"], default="sqlite")
    parser.add_argument("--sqlite-path", default="database/sqlite/jpais_graph.db")
    parser.add_argument("--dry-run", action="store_true", default=True)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()

    dry_run = not args.execute
    manifest = validate_manifest(args.manifest, require_human_approval=True)
    backend = create_graph_backend(args.backend, args.sqlite_path)
    result = ingest_dataset(
        backend,
        manifest["dataset_path"],
        manifest_id=manifest["manifest_id"],
        dry_run=dry_run,
    )
    backend.close()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
