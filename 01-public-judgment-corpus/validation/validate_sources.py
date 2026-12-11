"""Validation utility for source registry records against source.schema.json."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

import jsonschema

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schemas" / "source.schema.json"


def validate_source_record(record: dict[str, Any]) -> tuple[bool, list[str]]:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    errors = [e.message for e in validator.iter_errors(record)]

    if record.get("source_reliability_status") == "UNVERIFIED" and record.get("collection_permission_status") in {
        "APPROVED_FOR_MANUAL_ACCESS",
        "APPROVED_FOR_AUTOMATED_ACCESS",
    }:
        errors.append("Unverified source cannot be approved for collection access")

    return len(errors) == 0, errors


def validate_all_sources_in_db(conn: sqlite3.Connection) -> dict[str, Any]:
    rows = conn.execute("SELECT * FROM sources").fetchall()
    failures: list[dict[str, Any]] = []
    for row in rows:
        rec = dict(row)
        rec.pop("created_at", None)
        rec.pop("updated_at", None)
        rec["is_synthetic"] = bool(rec.get("is_synthetic", 0))
        ok, errs = validate_source_record(rec)
        if not ok:
            failures.append({"source_id": rec.get("source_id"), "errors": errs})
    return {"total_checked": len(rows), "failure_count": len(failures), "failures": failures}
