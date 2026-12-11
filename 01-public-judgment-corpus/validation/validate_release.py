"""Validation utility for export manifests and release controls."""

from __future__ import annotations

import sqlite3
from typing import Any

REQUIRED_MANIFEST_FIELDS = {
    "export_id",
    "export_timestamp",
    "export_version",
    "record_count",
    "schema_version",
    "source_snapshot",
    "file_hashes",
    "classification",
    "approval_reference",
}


def validate_export_manifest(manifest: dict[str, Any]) -> tuple[bool, list[str]]:
    missing = sorted(REQUIRED_MANIFEST_FIELDS - set(manifest.keys()))
    errors = [f"Missing manifest field: {m}" for m in missing]
    if "record_count" in manifest and not isinstance(manifest["record_count"], int):
        errors.append("record_count must be an integer")
    if "file_hashes" in manifest and not isinstance(manifest["file_hashes"], dict):
        errors.append("file_hashes must be a dict")
    return len(errors) == 0, errors


def validate_release_records_in_db(conn: sqlite3.Connection) -> dict[str, Any]:
    rows = conn.execute("SELECT * FROM release_records").fetchall()
    failures: list[dict[str, Any]] = []
    for row in rows:
        if row["release_status"] in {"ELIGIBLE_FOR_METADATA_EXTRACTION", "APPROVED_FOR_RELEASE"}:
            if not row["human_review_id"]:
                failures.append({"release_id": row["release_id"], "error": "Missing human_review_id"})
            if row["classification"] in {"RESTRICTED", "CONFIDENTIAL_QUARANTINE"}:
                failures.append({"release_id": row["release_id"], "error": "Restricted classification in release"})
    return {"total_checked": len(rows), "failure_count": len(failures), "failures": failures}
