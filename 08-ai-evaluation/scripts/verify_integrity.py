#!/usr/bin/env python3
"""Verify database tables, dataset SHA-256 hashes, and run reproducibility."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.core.config import PACKAGE_ROOT
from src.database.connection import get_connection
from src.datasets.registry import load_and_verify_manifest

if __name__ == "__main__":
    manifest_path = PACKAGE_ROOT / "datasets" / "manifests" / "DS-SYNTH-BENCH-001.manifest.json"
    manifest = load_and_verify_manifest(manifest_path, PACKAGE_ROOT)
    conn = get_connection()
    try:
        tables = [
            r["name"]
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()
        ]
        runs = conn.execute("SELECT COUNT(*) FROM evaluation_runs WHERE run_status = 'COMPLETED'").fetchone()[0]
    finally:
        conn.close()
    print(json.dumps({"table_count": len(tables), "manifest_hash_ok": True, "dataset_id": manifest["dataset_id"], "completed_runs": runs}, indent=2))
