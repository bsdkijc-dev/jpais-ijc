"""Core SQLite Corpus Registry service for JPAIS-IJC 01-public-judgment-corpus."""

from __future__ import annotations

import json
import logging
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

VALID_SOURCE_STATUSES = {
    "IDENTIFIED",
    "UNDER_ASSESSMENT",
    "ACCESS_REVIEW_REQUIRED",
    "APPROVED_FOR_MANUAL_ACCESS",
    "APPROVED_FOR_AUTOMATED_ACCESS",
    "RESTRICTED",
    "SUSPENDED",
    "REJECTED",
}

APPROVED_ACCESS_STATUSES = {
    "APPROVED_FOR_MANUAL_ACCESS",
    "APPROVED_FOR_AUTOMATED_ACCESS",
}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_connection(db_path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def transaction(conn: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
    try:
        conn.execute("BEGIN;")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise


def init_database(db_path: str | Path, schema_path: str | Path | None = None) -> None:
    if schema_path is None:
        schema_path = Path(__file__).resolve().parent.parent / "database" / "schema.sql"
    sql = Path(schema_path).read_text(encoding="utf-8")
    conn = get_connection(db_path)
    try:
        conn.executescript(sql)
    finally:
        conn.close()


def validate_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc) and "." in parsed.netloc
    except Exception:
        return False


def log_audit(
    conn: sqlite3.Connection,
    actor_id: str,
    action: str,
    entity_type: str,
    entity_id: str,
    previous_state: dict[str, Any] | str | None,
    new_state: dict[str, Any] | str | None,
    details: str,
) -> int:
    prev_str = json.dumps(previous_state, ensure_ascii=False) if isinstance(previous_state, dict) else previous_state
    new_str = json.dumps(new_state, ensure_ascii=False) if isinstance(new_state, dict) else new_state
    cur = conn.execute(
        """
        INSERT INTO audit_logs (
            event_timestamp, actor_id, action, entity_type, entity_id,
            previous_state, new_state, details
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (utc_now_iso(), actor_id, action, entity_type, entity_id, prev_str, new_str, details),
    )
    return int(cur.lastrowid)


def register_source(conn: sqlite3.Connection, source_data: dict[str, Any], actor_id: str = "system") -> str:
    source_url = source_data.get("source_url", "")
    if not validate_url(source_url):
        raise ValueError(f"Invalid source_url: {source_url!r}")

    reliability = source_data.get("source_reliability_status", "UNVERIFIED")
    perm_status = source_data.get("collection_permission_status", "IDENTIFIED")

    if perm_status not in VALID_SOURCE_STATUSES:
        raise ValueError(f"Invalid collection_permission_status: {perm_status!r}")

    # Enforce rule: unverified source cannot become approved
    if reliability == "UNVERIFIED" and perm_status in APPROVED_ACCESS_STATUSES:
        raise ValueError(
            "Unverified source cannot be registered with APPROVED_FOR_MANUAL_ACCESS or APPROVED_FOR_AUTOMATED_ACCESS"
        )

    now = utc_now_iso()
    source_id = source_data["source_id"]
    is_synthetic = 1 if source_data.get("is_synthetic") else 0

    with transaction(conn):
        conn.execute(
            """
            INSERT INTO sources (
                source_id, institution_name, source_name, source_type, official_domain,
                source_url, jurisdiction, available_document_types, access_method,
                access_conditions, collection_permission_status, rate_limit_requirements,
                terms_review_status, last_assessed_at, assessment_evidence,
                source_reliability_status, reviewer_role, is_synthetic, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                source_id,
                source_data["institution_name"],
                source_data["source_name"],
                source_data["source_type"],
                source_data["official_domain"],
                source_url,
                source_data["jurisdiction"],
                source_data["available_document_types"],
                source_data["access_method"],
                source_data["access_conditions"],
                perm_status,
                source_data.get("rate_limit_requirements", "CONSERVATIVE_PROVISIONAL_DEFAULT"),
                source_data.get("terms_review_status", "PENDING_GOVERNANCE_APPROVAL"),
                source_data.get("last_assessed_at"),
                source_data.get("assessment_evidence"),
                reliability,
                source_data.get("reviewer_role", "PENDING_HUMAN_REVIEW"),
                is_synthetic,
                now,
                now,
            ),
        )
        log_audit(
            conn,
            actor_id=actor_id,
            action="REGISTER_SOURCE",
            entity_type="SOURCE",
            entity_id=source_id,
            previous_state=None,
            new_state={"collection_permission_status": perm_status, "source_reliability_status": reliability},
            details=f"Registered source {source_data['source_name']} ({source_url})",
        )
    return source_id


def update_source_status(
    conn: sqlite3.Connection,
    source_id: str,
    new_permission_status: str,
    actor_id: str,
    reviewer_role: str,
    evidence: str,
) -> None:
    row = conn.execute("SELECT * FROM sources WHERE source_id = ?", (source_id,)).fetchone()
    if row is None:
        raise KeyError(f"Source not found: {source_id}")

    if new_permission_status not in VALID_SOURCE_STATUSES:
        raise ValueError(f"Invalid source status: {new_permission_status!r}")

    if row["source_reliability_status"] == "UNVERIFIED" and new_permission_status in APPROVED_ACCESS_STATUSES:
        raise ValueError("Unverified source cannot be approved for access")

    now = utc_now_iso()
    with transaction(conn):
        conn.execute(
            """
            UPDATE sources
            SET collection_permission_status = ?, reviewer_role = ?,
                assessment_evidence = ?, last_assessed_at = ?, updated_at = ?
            WHERE source_id = ?
            """,
            (new_permission_status, reviewer_role, evidence, now, now, source_id),
        )
        log_audit(
            conn,
            actor_id=actor_id,
            action="UPDATE_SOURCE_STATUS",
            entity_type="SOURCE",
            entity_id=source_id,
            previous_state={"collection_permission_status": row["collection_permission_status"]},
            new_state={"collection_permission_status": new_permission_status},
            details=evidence,
        )


def register_document(
    conn: sqlite3.Connection,
    doc_data: dict[str, Any],
    actor_id: str = "system",
    custody_note: str = "Initial registration",
) -> str:
    source_id = doc_data["source_id"]
    src = conn.execute("SELECT * FROM sources WHERE source_id = ?", (source_id,)).fetchone()
    if src is None:
        raise KeyError(f"Cannot register document: unknown source_id {source_id}")

    now = utc_now_iso()
    doc_id = doc_data["corpus_document_id"]
    is_synthetic = 1 if doc_data.get("is_synthetic") else 0
    classification = doc_data.get("classification", "S0_SYNTHETIC" if is_synthetic else "PUBLIC_PROVISIONAL")

    with transaction(conn):
        conn.execute(
            """
            INSERT INTO corpus_documents (
                corpus_document_id, source_document_name, source_id, source_url,
                original_filename, local_storage_path, file_size_bytes, mime_type,
                sha256, imported_at, import_method, document_integrity_status,
                processing_status, classification, privacy_review_status, release_status,
                court_name, case_number, judgment_date, case_type,
                current_version_number, is_synthetic, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                doc_id,
                doc_data["source_document_name"],
                source_id,
                doc_data.get("source_url"),
                doc_data["original_filename"],
                doc_data["local_storage_path"],
                doc_data["file_size_bytes"],
                doc_data["mime_type"],
                doc_data["sha256"],
                doc_data.get("imported_at", now),
                doc_data["import_method"],
                doc_data.get("document_integrity_status", "NOT_CHECKED"),
                doc_data.get("processing_status", "REGISTERED"),
                classification,
                doc_data.get("privacy_review_status", "NOT_SCREENED"),
                doc_data.get("release_status", "NOT_APPROVED"),
                doc_data.get("court_name"),
                doc_data.get("case_number"),
                doc_data.get("judgment_date"),
                doc_data.get("case_type"),
                1,
                is_synthetic,
                now,
                now,
            ),
        )

        version_id = f"VER-{uuid.uuid4().hex[:12].upper()}"
        conn.execute(
            """
            INSERT INTO document_versions (
                version_id, corpus_document_id, version_number, previous_version_id,
                sha256, local_storage_path, storage_tier, change_reason, created_by, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                version_id,
                doc_id,
                1,
                None,
                doc_data["sha256"],
                doc_data["local_storage_path"],
                "ORIGINAL",
                custody_note,
                actor_id,
                now,
            ),
        )

        hash_id = f"HASH-{uuid.uuid4().hex[:12].upper()}"
        conn.execute(
            """
            INSERT INTO document_hashes (
                hash_id, corpus_document_id, algorithm, digest_hex, computed_at, computed_by
            ) VALUES (?, ?, 'SHA-256', ?, ?, ?)
            """,
            (hash_id, doc_id, doc_data["sha256"], now, actor_id),
        )

        event_id = f"EVT-{uuid.uuid4().hex[:12].upper()}"
        conn.execute(
            """
            INSERT INTO collection_events (
                event_id, source_id, corpus_document_id, collection_method,
                event_status, operator_id, request_url, http_status, event_timestamp, notes
            ) VALUES (?, ?, ?, ?, 'COMPLETED', ?, ?, NULL, ?, ?)
            """,
            (
                event_id,
                source_id,
                doc_id,
                doc_data["import_method"],
                actor_id,
                doc_data.get("source_url"),
                now,
                custody_note,
            ),
        )

        prov_id = f"PROV-{uuid.uuid4().hex[:12].upper()}"
        custody_chain = [
            {
                "step": 1,
                "action": "ACQUIRED",
                "timestamp": now,
                "actor": actor_id,
                "sha256": doc_data["sha256"],
                "storage_path": doc_data["local_storage_path"],
            }
        ]
        conn.execute(
            """
            INSERT INTO provenance_records (
                provenance_id, corpus_document_id, source_id, collection_event_id,
                source_url, acquired_at, acquired_by, original_sha256,
                custody_chain_json, provenance_verified, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                prov_id,
                doc_id,
                source_id,
                event_id,
                doc_data.get("source_url"),
                now,
                actor_id,
                doc_data["sha256"],
                json.dumps(custody_chain, ensure_ascii=False),
                1 if doc_data.get("source_url") or doc_data["import_method"] == "LOCAL_FILE_IMPORT" else 0,
                now,
            ),
        )

        log_audit(
            conn,
            actor_id=actor_id,
            action="REGISTER_DOCUMENT",
            entity_type="DOCUMENT",
            entity_id=doc_id,
            previous_state=None,
            new_state={"sha256": doc_data["sha256"], "classification": classification},
            details=f"Registered document {doc_data['original_filename']} from {source_id}",
        )
    return doc_id


def add_document_version(
    conn: sqlite3.Connection,
    corpus_document_id: str,
    new_sha256: str,
    new_storage_path: str,
    storage_tier: str,
    change_reason: str,
    actor_id: str,
) -> str:
    doc = conn.execute(
        "SELECT * FROM corpus_documents WHERE corpus_document_id = ?",
        (corpus_document_id,),
    ).fetchone()
    if doc is None:
        raise KeyError(f"Document not found: {corpus_document_id}")

    latest = conn.execute(
        """
        SELECT * FROM document_versions
        WHERE corpus_document_id = ?
        ORDER BY version_number DESC LIMIT 1
        """,
        (corpus_document_id,),
    ).fetchone()
    if latest is None:
        raise RuntimeError(f"No base version found for {corpus_document_id}")

    next_num = int(latest["version_number"]) + 1
    version_id = f"VER-{uuid.uuid4().hex[:12].upper()}"
    now = utc_now_iso()

    with transaction(conn):
        conn.execute(
            """
            INSERT INTO document_versions (
                version_id, corpus_document_id, version_number, previous_version_id,
                sha256, local_storage_path, storage_tier, change_reason, created_by, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                version_id,
                corpus_document_id,
                next_num,
                latest["version_id"],
                new_sha256,
                new_storage_path,
                storage_tier,
                change_reason,
                actor_id,
                now,
            ),
        )
        conn.execute(
            """
            UPDATE corpus_documents
            SET current_version_number = ?, updated_at = ?
            WHERE corpus_document_id = ?
            """,
            (next_num, now, corpus_document_id),
        )
        log_audit(
            conn,
            actor_id=actor_id,
            action="ADD_DOCUMENT_VERSION",
            entity_type="DOCUMENT_VERSION",
            entity_id=version_id,
            previous_state={"version_number": latest["version_number"], "sha256": latest["sha256"]},
            new_state={"version_number": next_num, "sha256": new_sha256, "storage_tier": storage_tier},
            details=change_reason,
        )
    return version_id


def record_human_review(
    conn: sqlite3.Connection,
    target_type: str,
    target_id: str,
    reviewer_id: str,
    reviewer_role: str,
    decision: str,
    rationale: str,
    evidence_ref: str | None = None,
) -> str:
    review_id = f"REV-{uuid.uuid4().hex[:12].upper()}"
    now = utc_now_iso()
    with transaction(conn):
        conn.execute(
            """
            INSERT INTO human_review_records (
                review_id, target_type, target_id, reviewer_id, reviewer_role,
                decision, decision_rationale, evidence_ref, reviewed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (review_id, target_type, target_id, reviewer_id, reviewer_role, decision, rationale, evidence_ref, now),
        )
        log_audit(
            conn,
            actor_id=reviewer_id,
            action="RECORD_HUMAN_REVIEW",
            entity_type=target_type,
            entity_id=target_id,
            previous_state=None,
            new_state={"review_id": review_id, "decision": decision},
            details=rationale,
        )
    return review_id
