"""Tests 26-30 + eligibility gate: sensitive content, export blocking, manifest, audit logs."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from annotation.annotation_engine import AnnotationEngine, EligibilityGateError
from annotation.annotation_validator import scan_sensitive_content, validate_annotation
from database.models import AnnotationDatabase
from services.export_service import ExportGateError, export_dataset


EXAMPLE_PATH = Path(__file__).resolve().parent.parent / "examples" / "synthetic_annotation.json"


def test_ineligible_or_unscreened_document_blocked(memory_db: AnnotationDatabase) -> None:
    engine = AnnotationEngine(memory_db)
    with pytest.raises(EligibilityGateError):
        engine.annotate_judgment(
            judgment_text="PUTUSAN",
            metadata={
                "judgment_id": "J-BLOCK",
                "document_id": "D-BLOCK",
                "eligibility_status": "INELIGIBLE",
                "privacy_screening_status": "SYNTHETIC_SAFE",
            },
        )
    with pytest.raises(EligibilityGateError):
        engine.annotate_judgment(
            judgment_text="PUTUSAN",
            metadata={
                "judgment_id": "J-BLOCK-2",
                "document_id": "D-BLOCK-2",
                "eligibility_status": "ELIGIBLE",
                "privacy_screening_status": "UNSCREENED",
            },
        )


def test_sensitive_content_handling() -> None:
    hits = scan_sensitive_content("NIK 3174010101900001 dan email test@example.com")
    assert "INDONESIAN_NIK" in hits
    assert "EMAIL_ADDRESS" in hits

    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    pub_pii = copy.deepcopy(record)
    pub_pii["classification"] = "PUBLIC"
    pub_pii["content"]["description"] = "Contains NIK 3174010101900001"
    ok, errors = validate_annotation(pub_pii)
    assert ok is False
    assert any("Sensitive PII" in e for e in errors)


def test_restricted_and_unverified_export_blocking(tmp_path: Path) -> None:
    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))

    # Unverified record blocked from APPROVED_PUBLIC
    with pytest.raises(ExportGateError):
        export_dataset(
            [record],
            tmp_path / "pub_fail_1",
            export_tier="APPROVED_PUBLIC",
            release_approval_reference="REL-2026-001",
            strict=True,
        )

    # Restricted record even if verified is blocked from APPROVED_PUBLIC
    restricted = copy.deepcopy(record)
    restricted["classification"] = "RESTRICTED"
    restricted["origin"] = "HUMAN_VERIFIED"
    restricted["review_status"] = "VERIFIED"
    with pytest.raises(ExportGateError):
        export_dataset(
            [restricted],
            tmp_path / "pub_fail_2",
            export_tier="APPROVED_PUBLIC",
            release_approval_reference="REL-2026-001",
            strict=True,
        )


def test_export_manifest_and_multiformat_output(tmp_path: Path) -> None:
    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    verified_pub = copy.deepcopy(record)
    verified_pub["classification"] = "PUBLIC"
    verified_pub["origin"] = "HUMAN_VERIFIED"
    verified_pub["review_status"] = "VERIFIED"

    res = export_dataset(
        [verified_pub],
        tmp_path / "pub_ok",
        export_tier="APPROVED_PUBLIC",
        release_approval_reference="REL-2026-001",
        strict=True,
    )
    manifest = res["manifest"]
    assert manifest["export_id"].startswith("EXP-APPROVED_PUBLIC-")
    assert manifest["annotation_schema_version"] == "1.0"
    assert manifest["release_approval_reference"] == "REL-2026-001"
    assert len(manifest["source_references"]) == 1
    for fmt in ("json", "jsonl", "csv", "sqlite", "duckdb"):
        assert Path(res["files"][fmt]).exists()


def test_audit_log_integrity(memory_db: AnnotationDatabase) -> None:
    record = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    memory_db.save_annotation(record, actor_id="TEST_RUNNER")
    with memory_db.connection() as conn:
        rows = conn.execute("SELECT * FROM audit_logs WHERE entity_id = ?", (record["annotation_id"],)).fetchall()
    assert len(rows) >= 1
    assert rows[0]["actor_id"] == "TEST_RUNNER"
