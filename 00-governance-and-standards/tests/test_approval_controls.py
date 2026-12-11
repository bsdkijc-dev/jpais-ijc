"""Tests for human approval controls, invalid approval records, and audit record generation."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from validation.validate_governance import validate_approval_record, validate_publication_gate
from validation.validate_schemas import EXAMPLES_DIR, append_audit_record, load_json, load_yaml


def test_automated_approval_rejected() -> None:
    app = copy.deepcopy(load_json(EXAMPLES_DIR / "synthetic_approval.json"))
    app["reviewer_role"] = "AUTOMATED"
    app["decision"] = "APPROVED"
    errors = validate_approval_record(app)
    assert any("prohibited" in e.lower() or "Schema error" in e for e in errors)


def test_invalid_approval_record_missing_evidence() -> None:
    app = copy.deepcopy(load_json(EXAMPLES_DIR / "synthetic_approval.json"))
    app["evidence_reference"] = ""
    errors = validate_approval_record(app)
    assert len(errors) >= 1


def test_missing_human_approval_blocks_release() -> None:
    ds = copy.deepcopy(load_yaml(EXAMPLES_DIR / "synthetic_dataset_record.yaml"))
    ds["publication_status"] = "RELEASED"
    prov = load_json(EXAMPLES_DIR / "synthetic_provenance.json")
    app = load_json(EXAMPLES_DIR / "synthetic_approval.json")  # PENDING_HUMAN_REVIEW

    errors = validate_publication_gate(
        ds,
        {prov["provenance_id"]: prov},
        {app["approval_id"]: app},
    )
    assert any("PENDING_HUMAN_REVIEW" in e for e in errors)


def test_audit_record_generation(tmp_path: Path) -> None:
    audit_file = tmp_path / "test_audit.jsonl"
    append_audit_record("pytest_audit_check", "PASS", {"checked": 1}, audit_path=audit_file)
    assert audit_file.exists()
    lines = audit_file.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    payload = json.loads(lines[0])
    assert payload["tool"] == "pytest_audit_check"
    assert payload["status"] == "PASS"
