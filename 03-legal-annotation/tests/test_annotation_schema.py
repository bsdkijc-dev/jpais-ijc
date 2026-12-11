"""Tests 1-3 + DB schema: valid schema, missing judgment ID, invalid category, 20 SQLite tables."""

from __future__ import annotations

import copy
import json
from pathlib import Path

from annotation.annotation_validator import validate_annotation
from database.models import AnnotationDatabase


EXAMPLE_PATH = Path(__file__).resolve().parent.parent / "examples" / "synthetic_annotation.json"


def test_valid_annotation_schema() -> None:
    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    ok, errors = validate_annotation(record)
    assert ok is True, f"Expected valid schema, got errors: {errors}"


def test_missing_judgment_id_rejected() -> None:
    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    del record["judgment_id"]
    ok, errors = validate_annotation(record)
    assert ok is False
    assert any("judgment_id" in e for e in errors)


def test_invalid_annotation_category_rejected() -> None:
    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    bad = copy.deepcopy(record)
    bad["annotation_type"] = "INVALID_MADE_UP_CATEGORY"
    ok, errors = validate_annotation(bad)
    assert ok is False
    assert any("Schema validation error" in e for e in errors)


def test_database_has_all_20_tables(memory_db: AnnotationDatabase) -> None:
    tables = memory_db.list_tables()
    assert len(tables) == 20
    assert "annotations" in tables
    assert "adjudication_records" in tables
    assert "audit_logs" in tables
