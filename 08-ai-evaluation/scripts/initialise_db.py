#!/usr/bin/env python3
"""Initialise local SQLite evaluation database."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.database.migrations import initialise_database

if __name__ == "__main__":
    applied = initialise_database()
    print(json.dumps({"status": "initialised", "applied_migrations": applied}, indent=2))
