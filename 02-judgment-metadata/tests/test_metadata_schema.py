"""Tests for canonical metadata JSON schema, missing judgment ID, schema version compatibility, and auto-verification block."""

import copy
import json
from pathlib import Path

from validation.validate_metadata import check_schema_version_compatibility, validate_metadata_record

EXAMPLE_PATH = Path(__file__).resolve().parent.parent / "examples" / "synthetic_judgment_metadata.json"


def _load_valid_fixture():
    return json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))


def test_valid_metadata_schema():
    rec = _load_valid_fixture()
    res = validate_metadata_record(rec)
    assert res.is_valid, f"Expected valid fixture, got errors: {res.errors}"


def test_missing_judgment_id():
    rec = _load_valid_fixture()
    del rec["judgment_id"]
    res = validate_metadata_record(rec)
    assert not res.is_valid
    assert any("judgment_id" in e for e in res.errors)


def test_schema_version_compatibility():
    assert check_schema_version_compatibility("1.0.0").is_valid
    assert check_schema_version_compatibility("1.2.3").is_valid
    incompat = check_schema_version_compatibility("2.0.0")
    assert not incompat.is_valid
    assert any("Incompatible schema major version" in e for e in incompat.errors)


def test_unverified_metadata_cannot_be_marked_verified_automatically():
    rec = _load_valid_fixture()
    rec["quality_and_verification"]["human_review_status"] = "VERIFIED"
    rec["quality_and_verification"]["reviewer_role"] = None
    rec["quality_and_verification"]["review_timestamp"] = None
    res = validate_metadata_record(rec)
    assert not res.is_valid
    assert any("cannot mark metadata verified" in e for e in res.errors)
