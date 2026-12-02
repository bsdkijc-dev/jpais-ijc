#!/usr/bin/env python3
"""Create a timestamped JSON backup of the knowledge graph."""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.graph_exporter import export_graph
from src.graph_manager import create_graph_backend


def main() -> None:
    parser = argparse.ArgumentParser(description="Backup JPAIS-IJC Knowledge Graph.")
    parser.add_argument("--backend", choices=["sqlite", "neo4j"], default="sqlite")
    parser.add_argument("--sqlite-path", default="database/sqlite/jpais_graph.db")
    parser.add_argument("--backup-dir", default="database/backups")
    args = parser.parse_args()

    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    target_dir = Path(args.backup_dir) / f"backup_{ts}"
    backend = create_graph_backend(args.backend, args.sqlite_path)
    manifest = export_graph(backend, target_dir, fmt="json", public_only=False, dataset_classification="BACKUP")
    backend.close()
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
