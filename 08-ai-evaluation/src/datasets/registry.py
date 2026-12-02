"""Dataset registry and manifest loader."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from src.core.exceptions import ProvenanceError
from src.core.hashing import sha256_file
from src.database.repository import register_dataset


def load_and_verify_manifest(manifest_path: Path, base_dir: Path) -> dict[str, Any]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    rel_ref = manifest["source_reference"]
    data_path = base_dir / rel_ref
    if not data_path.exists():
        raise ProvenanceError(f"Dataset file missing: {data_path}")
    actual_hash = sha256_file(data_path)
    if actual_hash != manifest["source_hash"]:
        raise ProvenanceError(
            f"SHA-256 mismatch for {data_path}: expected {manifest['source_hash']}, got {actual_hash}"
        )
    return manifest


def register_manifest_in_db(conn: sqlite3.Connection, manifest: dict[str, Any]) -> str:
    return register_dataset(
        conn=conn,
        dataset_id=manifest["dataset_id"],
        dataset_name=manifest["dataset_name"],
        source_type=manifest["source_type"],
        legal_domain=manifest["legal_domain"],
        version=manifest["dataset_version"],
        file_path=manifest["source_reference"],
        source_reference=manifest["source_reference"],
        source_hash=manifest["source_hash"],
        record_count=int(manifest["record_count"]),
        description=manifest["dataset_description"],
        annotation_guideline_version=manifest.get("annotation_guideline_version", "1.0"),
    )
