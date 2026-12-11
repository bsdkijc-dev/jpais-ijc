"""Tests for SHA-256 hashing, immutability, versioning, audit logs, and FK enforcement."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Callable

import pytest

from collectors.local_file_importer import import_local_pdf
from processing.hash_documents import compute_sha256
from processing.pdf_inspector import inspect_pdf, record_pdf_inspection
from processing.privacy_risk_scanner import screen_document_privacy
from services.corpus_registry import add_document_version
from services.integrity_service import verify_document_integrity


def test_sha256_is_reproducible(make_text_pdf: Callable[[str, str], Path]) -> None:
    """Test 6: SHA-256 calculation is deterministic and reproducible."""
    pdf = make_text_pdf("repro.pdf", "Putusan Nomor 1/PDT/2026/SYN")
    h1 = compute_sha256(pdf)
    h2 = compute_sha256(pdf)
    assert len(h1) == 64
    assert h1 == h2


def test_original_documents_remain_unchanged(
    db_conn: sqlite3.Connection,
    synthetic_source: str,
    tmp_path: Path,
    make_text_pdf: Callable[[str, str], Path],
) -> None:
    """Test 9: Original documents remain byte-for-byte unchanged through inspection and screening."""
    src_pdf = make_text_pdf("original_judgment.pdf", "Putusan Pengadilan Negeri Sintetis Nomor 10/Pdt.G/2026")
    originals_dir = tmp_path / "originals"
    res = import_local_pdf(
        db_conn,
        source_file=src_pdf,
        originals_dir=originals_dir,
        source_id=synthetic_source,
        operator_id="op_1",
        source_url="https://putusan-synthetic.local/10",
        is_synthetic=True,
    )
    doc_id = res["corpus_document_id"]
    orig_path = Path(res["local_storage_path"])
    before_bytes = orig_path.read_bytes()
    before_hash = compute_sha256(orig_path)

    insp = inspect_pdf(orig_path)
    record_pdf_inspection(db_conn, doc_id, insp)
    screen_document_privacy(db_conn, doc_id)
    integrity = verify_document_integrity(db_conn, doc_id)

    assert orig_path.read_bytes() == before_bytes
    assert compute_sha256(orig_path) == before_hash
    assert integrity["integrity_status"] == "VALID"


def test_audit_logs_record_critical_actions_and_are_immutable(
    db_conn: sqlite3.Connection,
    synthetic_source: str,
    tmp_path: Path,
    make_text_pdf: Callable[[str, str], Path],
) -> None:
    """Test 15: Audit logs record critical actions and cannot be updated or deleted."""
    src_pdf = make_text_pdf("audit_test.pdf", "Putusan Sintetis")
    res = import_local_pdf(
        db_conn,
        source_file=src_pdf,
        originals_dir=tmp_path / "originals",
        source_id=synthetic_source,
        operator_id="op_audit",
        source_url="https://putusan-synthetic.local/audit",
        is_synthetic=True,
    )
    logs = db_conn.execute(
        "SELECT action FROM audit_logs WHERE entity_id = ?",
        (res["corpus_document_id"],),
    ).fetchall()
    actions = [r["action"] for r in logs]
    assert "REGISTER_DOCUMENT" in actions

    with pytest.raises(sqlite3.IntegrityError, match="immutable"):
        db_conn.execute("UPDATE audit_logs SET details = 'tampered' WHERE audit_id = 1")
    with pytest.raises(sqlite3.IntegrityError, match="immutable"):
        db_conn.execute("DELETE FROM audit_logs WHERE audit_id = 1")


def test_document_version_changes_are_traceable(
    db_conn: sqlite3.Connection,
    synthetic_source: str,
    tmp_path: Path,
    make_text_pdf: Callable[[str, str], Path],
) -> None:
    """Test 16: Document version changes create linked version records without overwriting v1."""
    src_pdf = make_text_pdf("ver1.pdf", "Putusan Versi 1")
    res = import_local_pdf(
        db_conn,
        source_file=src_pdf,
        originals_dir=tmp_path / "originals",
        source_id=synthetic_source,
        operator_id="op_ver",
        source_url="https://putusan-synthetic.local/ver1",
        is_synthetic=True,
    )
    doc_id = res["corpus_document_id"]
    deriv_pdf = make_text_pdf("ver2_redacted.pdf", "Putusan Versi 2 Redacted")
    v2_hash = compute_sha256(deriv_pdf)

    add_document_version(
        db_conn,
        corpus_document_id=doc_id,
        new_sha256=v2_hash,
        new_storage_path=str(deriv_pdf),
        storage_tier="REDACTED_DERIVATIVE",
        change_reason="Human-approved redacted derivative",
        actor_id="reviewer_1",
    )

    versions = db_conn.execute(
        "SELECT * FROM document_versions WHERE corpus_document_id = ? ORDER BY version_number ASC",
        (doc_id,),
    ).fetchall()
    assert len(versions) == 2
    assert versions[0]["storage_tier"] == "ORIGINAL"
    assert versions[1]["previous_version_id"] == versions[0]["version_id"]
    assert versions[1]["storage_tier"] == "REDACTED_DERIVATIVE"


def test_database_foreign_keys_are_enforced(db_conn: sqlite3.Connection) -> None:
    """Test 19: Foreign key constraints reject orphan records."""
    with pytest.raises(sqlite3.IntegrityError):
        db_conn.execute(
            """
            INSERT INTO corpus_documents (
                corpus_document_id, source_document_name, source_id, original_filename,
                local_storage_path, file_size_bytes, mime_type, sha256, imported_at,
                import_method, created_at, updated_at
            ) VALUES (
                'CORPUS-SYN-ORPHAN', 'Orphan', 'SRC-DOES-NOT-EXIST', 'orphan.pdf',
                '/tmp/orphan.pdf', 100, 'application/pdf', 'a', '2026-12-11T00:00:00Z',
                'MANUAL_REGISTRATION', '2026-12-11T00:00:00Z', '2026-12-11T00:00:00Z'
            )
            """
        )
