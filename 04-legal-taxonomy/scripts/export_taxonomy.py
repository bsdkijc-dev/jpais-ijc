#!/usr/bin/env python3
"""Export taxonomy to JSON, CSV, YAML, JSON-LD, or RDF/Turtle."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.db import get_connection
from src.taxonomy_exporter import TaxonomyExporter


def main() -> int:
    parser = argparse.ArgumentParser(description="Export JPAIS-IJC 04-legal-taxonomy.")
    parser.add_argument("--db", type=Path, default=BASE_DIR / "database" / "taxonomy.sqlite")
    parser.add_argument(
        "--format",
        choices=["json", "csv", "yaml", "jsonld", "ttl", "all"],
        default="json",
    )
    parser.add_argument("--out-dir", type=Path, default=BASE_DIR / "data" / "exports")
    args = parser.parse_args()

    conn = get_connection(args.db)
    exp = TaxonomyExporter(conn)

    formats = ["json", "csv", "yaml", "jsonld", "ttl"] if args.format == "all" else [args.format]
    for fmt in formats:
        if fmt == "json":
            p = exp.export_json(args.out_dir / "taxonomy.json")
        elif fmt == "csv":
            p = exp.export_csv(args.out_dir / "taxonomy.csv")
        elif fmt == "yaml":
            p = exp.export_yaml(args.out_dir / "taxonomy.yaml")
        elif fmt == "jsonld":
            p = exp.export_jsonld(args.out_dir / "taxonomy.jsonld")
        else:
            p = exp.export_turtle(args.out_dir / "taxonomy.ttl")
        print(f"Exported {fmt}: {p}")
    if args.format == "all":
        print(f"Exported legal_sources: {exp.export_legal_sources(args.out_dir / 'legal_sources.csv')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
