"""Release and eligibility gate enforcement service."""

from __future__ import annotations

import sqlite3
import uuid

from services.corpus_registry import log_audit, transaction, utc_now_iso
from services.provenance_service import verify_provenance_complete

BLOCKED_PRIVACY_STATUSES = {
    "NOT_SCREENED",
    "SCREENING_IN_PROGRESS",
    "FLAGGED_FOR_REVIEW",
    "HUMAN_REVIEW_REQUIRED",
    "REVIEWED_RESTRICTED",
    "REJECTED_FOR_RELEASE",
}

RESTRICTED_CLASSIFICATIONS = {"RESTRICTED", "CONFIDENTIAL_QUARANTINE"}


def check_eligibility_for_next_gate(conn: sqlite3.Connection, corpus_document_id: str) -> tuple[bool, list[str]]:
    """Check whether a document is eligible for Agent 003 (metadata extraction) / export."""
    reasons: list[str] = []
    doc = conn.execute(
        "SELECT * FROM corpus_documents WHERE corpus_document_id = ?",
        (corpus_document_id,),
    ).fetchone()
    if doc is None:
        return False, [f"Document not found: {corpus_document_id}"]

    prov_ok, prov_reasons = verify_provenance_complete(conn, corpus_document_id)
    if not prov_ok:
        reasons.extend(prov_reasons)

    if doc["document_integrity_status"] != "VALID":
        reasons.append(f"Integrity status is {doc['document_integrity_status']} (must be VALID)")

    if doc["classification"] in RESTRICTED_CLASSIFICATIONS:
        reasons.append(f"Classification {doc['classification']} is restricted from release")

    if doc["privacy_review_status"] in BLOCKED_PRIVACY_STATUSES:
        reasons.append(f"Privacy review status is {doc['privacy_review_status']} (human clearance required)")

    human_rev = conn.execute(
        """
        SELECT * FROM human_review_records
        WHERE target_id = ? AND decision IN ('APPROVED', 'APPROVED_WITH_CONDITIONS')
        ORDER BY reviewed_at DESC LIMIT 1
        """,
        (corpus_document_id,),
    ).fetchone()
    if human_rev is None:
        reasons.append("No approved human review record found")

    return len(reasons) == 0, reasons


def approve_for_release(
    conn: sqlite3.Connection,
    corpus_document_id: str,
    reviewer_id: str,
    reviewer_role: str,
    rationale: str,
    target_release_status: str = "ELIGIBLE_FOR_METADATA_EXTRACTION",
    governance_approval_status: str = "PENDING_GOVERNANCE_APPROVAL",
) -> dict[str, object]:
    """Attempt to advance a document through the release gate after human review."""
    eligible, reasons = check_eligibility_for_next_gate(conn, corpus_document_id)
    if not eligible:
        raise PermissionError("Release gate blocked: " + "; ".join(reasons))

    doc = conn.execute(
        "SELECT * FROM corpus_documents WHERE corpus_document_id = ?",
        (corpus_document_id,),
    ).fetchone()
    human_rev = conn.execute(
        """
        SELECT * FROM human_review_records
        WHERE target_id = ? AND decision IN ('APPROVED', 'APPROVED_WITH_CONDITIONS')
        ORDER BY reviewed_at DESC LIMIT 1
        """,
        (corpus_document_id,),
    ).fetchone()

    release_id = f"REL-{uuid.uuid4().hex[:12].upper()}"
    now = utc_now_iso()

    with transaction(conn):
        conn.execute(
            """
            INSERT INTO release_records (
                release_id, corpus_document_id, export_id, release_status,
                classification, human_review_id, governance_approval_status, released_at, notes
            ) VALUES (?, ?, NULL, ?, ?, ?, ?, ?, ?)
            """,
            (
                release_id,
                corpus_document_id,
                target_release_status,
                doc["classification"],
                human_rev["review_id"],
                governance_approval_status,
                now,
                rationale,
            ),
        )
        conn.execute(
            """
            UPDATE corpus_documents
            SET release_status = ?, processing_status = 'ELIGIBLE_FOR_NEXT_GATE', updated_at = ?
            WHERE corpus_document_id = ?
            """,
            (target_release_status, now, corpus_document_id),
        )
        log_audit(
            conn,
            actor_id=reviewer_id,
            action="RELEASE_GATE_APPROVED",
            entity_type="RELEASE",
            entity_id=release_id,
            previous_state={"release_status": doc["release_status"]},
            new_state={"release_status": target_release_status, "governance_approval_status": governance_approval_status},
            details=f"{reviewer_role}: {rationale}",
        )

    return {
        "release_id": release_id,
        "corpus_document_id": corpus_document_id,
        "release_status": target_release_status,
        "governance_approval_status": governance_approval_status,
    }
