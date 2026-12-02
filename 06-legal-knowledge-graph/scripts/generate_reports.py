#!/usr/bin/env python3
"""Generate graph inventory, quality, provenance, and relationship coverage reports."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.graph_manager import create_graph_backend
from src.reporting import generate_all_reports


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate JPAIS-IJC Knowledge Graph reports.")
    parser.add_argument("--backend", choices=["sqlite", "neo4j"], default="sqlite")
    parser.add_argument("--sqlite-path", default="database/sqlite/jpais_graph.db")
    parser.add_argument("--reports-dir", default="reports")
    args = parser.parse_args()

    backend = create_graph_backend(args.backend, args.sqlite_path)
    outputs = generate_all_reports(backend, args.reports_dir)
    backend.close()
    print(json.dumps(outputs, indent=2))


if __name__ == "__main__":
    main()
