"""Cryptographic integrity verification service."""

from __future__ import annotations

import sqlite3
import uuid
from pathlib import Path

from processing.hash_documents import compute_sha256
from services.corpus_registry import log_audit, transaction, utc_now_iso


def verify_document_integrity(
    conn: sqlite3.Connection,
    corpus_document_id: str,
    actor_id: str = "integrity_service",
    file_path_override: str | Path | None = None,
) -> dict[str, str]:
    doc = conn.execute(
        "SELECT * FROM corpus_documents WHERE corpus_document_id = ?",
        (corpus_document_id,),
    ).fetchone()
    if doc is None:
        raise KeyError(f"Document not found: {corpus_document_id}")

    target_path = Path(file_path_override or doc["local_storage_path"])
    expected_sha = doc["sha256"]
    now = utc_now_iso()
    check_id = f"CHK-{uuid.uuid4().hex[:12].upper()}"

    if not target_path.exists():
        observed_sha = "0" * 64
        status = "CORRUPTED"
        notes = f"File missing at {target_path}"
    else:
        observed_sha = compute_sha256(target_path)
        if observed_sha == expected_sha:
            status = "VALID"
            notes = "SHA-256 matches original registered digest"
        else:
            status = "CORRUPTED"
            notes = f"SHA-256 mismatch: expected {expected_sha}, observed {observed_sha}"

    with transaction(conn):
        conn.execute(
            """
            INSERT INTO integrity_checks (
                check_id, corpus_document_id, expected_sha256, observed_sha256,
                integrity_status, checked_at, checked_by, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (check_id, corpus_document_id, expected_sha, observed_sha, status, now, actor_id, notes),
        )
        conn.execute(
            """
            UPDATE corpus_documents
            SET document_integrity_status = ?, updated_at = ?
            WHERE corpus_document_id = ?
            """,
            (status, now, corpus_document_id),
        )
        log_audit(
            conn,
            actor_id=actor_id,
            action="INTEGRITY_CHECK",
            entity_type="DOCUMENT",
            entity_id=corpus_document_id,
            previous_state={"document_integrity_status": doc["document_integrity_status"]},
            new_state={"document_integrity_status": status, "observed_sha256": observed_sha},
            details=notes,
        )

    return {
        "check_id": check_id,
        "corpus_document_id": corpus_document_id,
        "expected_sha256": expected_sha,
        "observed_sha256": observed_sha,
        "integrity_status": status,
        "notes": notes,
    }
