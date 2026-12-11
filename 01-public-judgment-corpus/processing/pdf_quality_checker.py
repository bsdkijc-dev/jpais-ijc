"""PDF technical quality checker and quality review recorder."""

from __future__ import annotations

import sqlite3
import uuid

from processing.pdf_inspector import PDFInspectionResult
from services.corpus_registry import log_audit, transaction, utc_now_iso
from services.provenance_service import verify_provenance_complete


def evaluate_pdf_quality(
    conn: sqlite3.Connection,
    corpus_document_id: str,
    inspection: PDFInspectionResult,
    metadata_verified: bool = False,
    actor_id: str = "pdf_quality_checker",
) -> dict[str, object]:
    """Evaluate technical quality and provenance completeness for a corpus document."""
    prov_ok, prov_reasons = verify_provenance_complete(conn, corpus_document_id)

    technical_valid = (
        inspection.valid_pdf_signature
        and inspection.is_readable
        and not inspection.is_corrupted
        and not inspection.is_encrypted
        and not inspection.has_unexpected_embedded_content
        and inspection.page_count > 0
    )

    score = 0.0
    if technical_valid:
        score += 0.5
    if inspection.has_extractable_text:
        score += 0.2
    if prov_ok:
        score += 0.2
    if metadata_verified:
        score += 0.1

    if not technical_valid or not prov_ok:
        status = "FAIL"
    elif inspection.is_scan_only or not metadata_verified:
        status = "PASS_WITH_LIMITATIONS"
    else:
        status = "PASS"

    notes_parts = [inspection.inspection_notes]
    if prov_reasons:
        notes_parts.append("Provenance issues: " + "; ".join(prov_reasons))
    if inspection.is_scan_only:
        notes_parts.append("Scan-only PDF requires separate OCR derivative")
    review_notes = " | ".join(notes_parts)

    review_id = f"QUAL-{uuid.uuid4().hex[:12].upper()}"
    now = utc_now_iso()

    with transaction(conn):
        conn.execute(
            """
            INSERT INTO quality_reviews (
                quality_review_id, corpus_document_id, technical_valid,
                metadata_verified, provenance_complete, quality_score,
                quality_status, review_notes, reviewed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                review_id,
                corpus_document_id,
                int(technical_valid),
                int(metadata_verified),
                int(prov_ok),
                round(score, 4),
                status,
                review_notes,
                now,
            ),
        )
        log_audit(
            conn,
            actor_id=actor_id,
            action="QUALITY_REVIEW",
            entity_type="DOCUMENT",
            entity_id=corpus_document_id,
            previous_state=None,
            new_state={"quality_status": status, "technical_valid": technical_valid, "provenance_complete": prov_ok},
            details=review_notes,
        )

    return {
        "quality_review_id": review_id,
        "corpus_document_id": corpus_document_id,
        "technical_valid": technical_valid,
        "metadata_verified": metadata_verified,
        "provenance_complete": prov_ok,
        "quality_score": round(score, 4),
        "quality_status": status,
        "review_notes": review_notes,
    }
