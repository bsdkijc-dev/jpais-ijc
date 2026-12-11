"""Tests for JSON schemas, valid dataset registration, invalid annotation, and duplicate judgment IDs."""

from __future__ import annotations

import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from validation.validate_dataset_registry import validate_dataset_records, validate_judgment_records
from validation.validate_schemas import (
    EXAMPLES_DIR,
    load_json,
    load_yaml,
    run_schema_validation,
    validate_record_against_schema,
)


def test_all_schemas_and_examples_pass() -> None:
    passed, errors = run_schema_validation()
    assert passed, f"Expected all schemas/examples to pass, got: {errors}"


def test_valid_dataset_registration() -> None:
    ds = load_yaml(EXAMPLES_DIR / "synthetic_dataset_record.yaml")
    errors = validate_dataset_records([ds], ROOT / "VERSION_REGISTER.csv")
    assert errors == []


def test_missing_dataset_source_rejected() -> None:
    ds = copy.deepcopy(load_yaml(EXAMPLES_DIR / "synthetic_dataset_record.yaml"))
    ds["source"] = ""
    errors = validate_dataset_records([ds])
    assert any("source" in e.lower() for e in errors)


def test_duplicate_judgment_identifier_rejected() -> None:
    jdg1 = load_json(EXAMPLES_DIR / "synthetic_judgment_metadata.json")
    jdg2 = copy.deepcopy(jdg1)
    errors = validate_judgment_records([jdg1, jdg2])
    assert any("Duplicate judgment_id" in e for e in errors)


def test_invalid_annotation_schema_rejected() -> None:
    ann = copy.deepcopy(load_json(EXAMPLES_DIR / "synthetic_annotation.json"))
    ann["legal_issue"] = []  # minItems: 1 violated
    ann["confidence"] = 1.5  # maximum: 1.0 violated
    errors = validate_record_against_schema(ann, "annotation.schema.json")
    assert len(errors) >= 2
