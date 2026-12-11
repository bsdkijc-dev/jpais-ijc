"""Tests for publication gates: legal review, privacy review, unapproved release, and version history."""

from __future__ import annotations

import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from validation.validate_dataset_registry import validate_dataset_records
from validation.validate_governance import validate_publication_gate
from validation.validate_schemas import EXAMPLES_DIR, load_json, load_yaml


def _approved_fixture() -> tuple[dict, dict, dict]:
    ds = copy.deepcopy(load_yaml(EXAMPLES_DIR / "synthetic_dataset_record.yaml"))
    ds["publication_status"] = "RELEASED"
    prov = load_json(EXAMPLES_DIR / "synthetic_provenance.json")
    app = copy.deepcopy(load_json(EXAMPLES_DIR / "synthetic_approval.json"))
    app["decision"] = "APPROVED"
    return ds, prov, app


def test_missing_legal_review_blocks_release() -> None:
    ds, prov, app = _approved_fixture()
    ds["legal_review_status"] = "PENDING"
    errors = validate_publication_gate(ds, {prov["provenance_id"]: prov}, {app["approval_id"]: app})
    assert any("legal_review_status" in e for e in errors)


def test_missing_privacy_review_blocks_release() -> None:
    ds, prov, app = _approved_fixture()
    ds["classification"] = "P0"
    ds["privacy_review_status"] = "PENDING"
    errors = validate_publication_gate(ds, {prov["provenance_id"]: prov}, {app["approval_id"]: app})
    assert any("privacy_review_status" in e for e in errors)


def test_unapproved_publication_blocks_release() -> None:
    ds, prov, app = _approved_fixture()
    ds["approval_reference"] = "APP-MISSING-999"
    errors = validate_publication_gate(ds, {prov["provenance_id"]: prov}, {app["approval_id"]: app})
    assert any("approval_reference" in e for e in errors)


def test_incorrect_version_history_detected() -> None:
    ds = copy.deepcopy(load_yaml(EXAMPLES_DIR / "synthetic_dataset_record.yaml"))
    ds["version"] = "9.9.9"  # Mismatch against VERSION_REGISTER.csv (1.0.0)
    errors = validate_dataset_records([ds], ROOT / "VERSION_REGISTER.csv")
    assert any("Version mismatch" in e for e in errors)
