"""Unit tests for governance, gold-standard isolation, dataset versioning, and leakage-safe splitting."""

from __future__ import annotations

import pytest

from src.core.exceptions import DataLeakageError, GovernanceViolationError, PrivacyGateError, ProvenanceError
from src.core.hashing import sha256_text
from src.database.connection import transaction
from src.database.repository import register_benchmark, register_dataset
from src.datasets.registry import load_and_verify_manifest
from src.datasets.splitter import chronological_split, grouped_split, verify_no_group_leakage
from src.governance.approvals import record_human_approval
from src.governance.gold_standard import insert_gold_standard_label
from src.governance.status import validate_lifecycle_status


def test_benchmark_registration(temp_db):
    with transaction(temp_db) as conn:
        register_benchmark(conn, "BM-1", "Test Bench", "metadata", "SYNTHETIC", "1.0.0", "a" * 64, 5)
        row = conn.execute("SELECT * FROM evaluation_benchmarks WHERE benchmark_id='BM-1'").fetchone()
        assert row is not None
        assert row["source_type"] == "SYNTHETIC"


def test_dataset_versioning(temp_db):
    with transaction(temp_db) as conn:
        dv1 = register_dataset(conn, "DS-1", "Synth", "SYNTHETIC", "PERDATA", "1.0.0", "f1.json", "f1.json", "b" * 64, 10)
        dv2 = register_dataset(conn, "DS-1", "Synth", "SYNTHETIC", "PERDATA", "1.1.0", "f2.json", "f2.json", "c" * 64, 12)
        assert dv1 != dv2
        cnt = conn.execute("SELECT COUNT(*) FROM dataset_versions WHERE dataset_id='DS-1'").fetchone()[0]
        assert cnt == 2


def test_gold_standard_blocks_ai_candidate(temp_db):
    with transaction(temp_db) as conn:
        with pytest.raises(GovernanceViolationError):
            insert_gold_standard_label(conn, "REC-1", "annotation", {"label": "FACT"}, "AI_CANDIDATE", "VERIFIED", "REV-001")


def test_gold_standard_blocks_non_reviewer_id(temp_db):
    with transaction(temp_db) as conn:
        with pytest.raises(GovernanceViolationError):
            insert_gold_standard_label(conn, "REC-1", "annotation", {"label": "FACT"}, "SYNTHETIC", "VERIFIED", "USER-123")


def test_human_approval_blocks_autonomous_actor(temp_db):
    with transaction(temp_db) as conn:
        with pytest.raises(GovernanceViolationError):
            record_human_approval(conn, "DATASET", "DS-1", "AI-MODEL-1", "APPROVED_FOR_PUBLIC_RELEASE", "Auto approved")


def test_human_approval_blocks_public_release_with_privacy_flags(temp_db):
    with transaction(temp_db) as conn:
        conn.execute(
            "INSERT INTO privacy_assessments (assessment_id, target_type, target_id, automated_flags_count, findings_json, preliminary_status, human_review_status, assessed_at) VALUES ('PA1', 'DATASET', 'DS-PRIV', 2, '[]', 'FLAGGED', 'UNDER_REVIEW', '2026-01-01T00:00:00Z')"
        )
        with pytest.raises(PrivacyGateError):
            record_human_approval(conn, "DATASET", "DS-PRIV", "REV-001", "APPROVED_FOR_PUBLIC_RELEASE", "Releasing anyway")


def test_human_approval_succeeds_for_valid_reviewer(temp_db):
    with transaction(temp_db) as conn:
        aid = record_human_approval(conn, "BENCHMARK", "BM-1", "REV-007", "APPROVED_FOR_INTERNAL_USE", "Reviewed synthetic benchmark.")
        assert aid.startswith("APR-")


def test_invalid_lifecycle_status_raises():
    with pytest.raises(GovernanceViolationError):
        validate_lifecycle_status("MAGIC_AUTO_APPROVE")


def test_grouped_split_prevents_duplicate_leakage():
    records = [
        {"record_id": "R1", "group_key": "CASE-A"},
        {"record_id": "R2", "group_key": "CASE-A"},
        {"record_id": "R3", "group_key": "CASE-B"},
        {"record_id": "R4", "group_key": "CASE-C"},
    ]
    splits = grouped_split(records)
    # R1 and R2 share group_key CASE-A so they must land in the exact same split
    r1_split = [k for k, v in splits.items() if any(x["record_id"] == "R1" for x in v)][0]
    r2_split = [k for k, v in splits.items() if any(x["record_id"] == "R2" for x in v)][0]
    assert r1_split == r2_split


def test_verify_no_group_leakage_detects_leak():
    bad_splits = {
        "train": [{"record_id": "R1", "group_key": "SAME"}],
        "test": [{"record_id": "R2", "group_key": "SAME"}],
    }
    with pytest.raises(DataLeakageError):
        verify_no_group_leakage(bad_splits)


def test_chronological_split_separates_future_cases():
    records = [
        {"record_id": "R1", "judgment_date": "2022-05-01"},
        {"record_id": "R2", "judgment_date": "2024-06-01"},
        {"record_id": "R3", "judgment_date": "2025-03-01"},
    ]
    sp = chronological_split(records, train_end_date="2023-12-31", val_end_date="2024-12-31")
    assert [r["record_id"] for r in sp["train"]] == ["R1"]
    assert [r["record_id"] for r in sp["validation"]] == ["R2"]
    assert [r["record_id"] for r in sp["test"]] == ["R3"]


def test_manifest_hash_mismatch_raises(tmp_path):
    data_file = tmp_path / "data.json"
    data_file.write_text('{"a": 1}', encoding="utf-8")
    manifest = tmp_path / "m.json"
    manifest.write_text(f'{{"source_reference": "data.json", "source_hash": "{sha256_text("wrong")}"}}', encoding="utf-8")
    with pytest.raises(ProvenanceError):
        load_and_verify_manifest(manifest, tmp_path)
