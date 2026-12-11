"""Validation utility for corpus document records against corpus_record.schema.json."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

import jsonschema

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schemas" / "corpus_record.schema.json"


def validate_corpus_record(record: dict[str, Any]) -> tuple[bool, list[str]]:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    errors = [e.message for e in validator.iter_errors(record)]
    return len(errors) == 0, errors


def validate_all_corpus_records_in_db(conn: sqlite3.Connection) -> dict[str, Any]:
    rows = conn.execute("SELECT * FROM corpus_documents").fetchall()
    failures: list[dict[str, Any]] = []
    for row in rows:
        rec = dict(row)
        rec.pop("created_at", None)
        rec.pop("updated_at", None)
        rec["is_synthetic"] = bool(rec.get("is_synthetic", 0))
        ok, errs = validate_corpus_record(rec)
        if not ok:
            failures.append({"corpus_document_id": rec.get("corpus_document_id"), "errors": errs})
    return {"total_checked": len(rows), "failure_count": len(failures), "failures": failures}
