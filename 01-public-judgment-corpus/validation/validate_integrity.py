"""Validation utility for document integrity records."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

import jsonschema

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schemas" / "document_integrity.schema.json"


def validate_integrity_record(record: dict[str, Any]) -> tuple[bool, list[str]]:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    errors = [e.message for e in validator.iter_errors(record)]
    return len(errors) == 0, errors


def validate_all_integrity_checks_in_db(conn: sqlite3.Connection) -> dict[str, Any]:
    rows = conn.execute("SELECT * FROM integrity_checks").fetchall()
    failures: list[dict[str, Any]] = []
    for row in rows:
        rec = dict(row)
        ok, errs = validate_integrity_record(rec)
        if not ok:
            failures.append({"check_id": rec.get("check_id"), "errors": errs})
    return {"total_checked": len(rows), "failure_count": len(failures), "failures": failures}
