#!/usr/bin/env python3
"""Run automated quality validation on the knowledge graph."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.graph_manager import create_graph_backend
from src.graph_validator import validate_graph


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate JPAIS-IJC Knowledge Graph.")
    parser.add_argument("--backend", choices=["sqlite", "neo4j"], default="sqlite")
    parser.add_argument("--sqlite-path", default="database/sqlite/jpais_graph.db")
    args = parser.parse_args()

    backend = create_graph_backend(args.backend, args.sqlite_path)
    report = validate_graph(backend)
    backend.close()
    print(json.dumps(report, indent=2))
    if report["release_gate"] != "PASS":
        sys.exit(1)


if __name__ == "__main__":
    main()
