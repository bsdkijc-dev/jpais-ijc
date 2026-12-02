#!/usr/bin/env python3
"""Export knowledge graph to JSON, CSV, GraphML, RDF/Turtle, or JSON-LD."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.graph_exporter import export_graph
from src.graph_manager import create_graph_backend


def main() -> None:
    parser = argparse.ArgumentParser(description="Export JPAIS-IJC Knowledge Graph.")
    parser.add_argument("--format", choices=["json", "csv", "graphml", "turtle", "jsonld"], default="json")
    parser.add_argument("--output-dir", default="datasets/approved-public/exports")
    parser.add_argument("--backend", choices=["sqlite", "neo4j"], default="sqlite")
    parser.add_argument("--sqlite-path", default="database/sqlite/jpais_graph.db")
    args = parser.parse_args()

    backend = create_graph_backend(args.backend, args.sqlite_path)
    manifest = export_graph(backend, args.output_dir, fmt=args.format, public_only=True)
    backend.close()
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
