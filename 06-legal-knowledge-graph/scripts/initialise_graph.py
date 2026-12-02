#!/usr/bin/env python3
"""Initialise the JPAIS-IJC Legal Knowledge Graph backend (SQLite or Neo4j)."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.graph_manager import create_graph_backend


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialise JPAIS-IJC Knowledge Graph database.")
    parser.add_argument("--backend", choices=["sqlite", "neo4j"], default="sqlite")
    parser.add_argument("--sqlite-path", default="database/sqlite/jpais_graph.db")
    args = parser.parse_args()

    backend = create_graph_backend(args.backend, args.sqlite_path)
    backend.initialise()
    backend.close()
    print(f"Initialised {args.backend} graph backend successfully.")


if __name__ == "__main__":
    main()
