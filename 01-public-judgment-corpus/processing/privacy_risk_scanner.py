"""Preliminary privacy and publication-risk scanner (mandatory gate)."""

from __future__ import annotations

import json
import re
import sqlite3
import uuid
from pathlib import Path

from pypdf import PdfReader

from services.corpus_registry import log_audit, transaction, utc_now_iso

SCANNER_VERSION = "1.0.0"

PRIVACY_PATTERNS: dict[str, tuple[str, re.Pattern[str]]] = {
    "NATIONAL_ID_NIK": (
        "HIGH",
        re.compile(r"\b(?:NIK|No\.?\s*KTP)\s*[:.]?\s*\d{16}\b|\b\d{16}\b", re.IGNORECASE),
    ),
    "TELEPHONE_NUMBER": (
        "MEDIUM",
        re.compile(r"\b(?:\+62|62|08)\d{8,12}\b"),
    ),
    "EMAIL_ADDRESS": (
        "MEDIUM",
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    ),
    "RESIDENTIAL_ADDRESS": (
        "MEDIUM",
        re.compile(r"\b(?:Jl\.|Jalan)\s+[A-Za-z0-9\s.,/-]{5,60}\b|\bRT\s*\d{1,3}\s*/\s*RW\s*\d{1,3}\b", re.IGNORECASE),
    ),
    "FINANCIAL_ACCOUNT": (
        "HIGH",
        re.compile(r"\b(?:No\.?\s*Rekening|Rekening|NPWP)\s*[:.]?\s*[\d.-]{10,20}\b", re.IGNORECASE),
    ),
    "CHILD_OR_MINOR_INFO": (
        "CRITICAL",
        re.compile(r"\b(?:anak\s+di\s+bawah\s+umur|korban\s+anak|perkara\s+anak|identitas\s+anak)\b", re.IGNORECASE),
    ),
    "PROTECTED_WITNESS": (
        "CRITICAL",
        re.compile(r"\b(?:saksi\s+pelapor|saksi\s+mahkota|LPSK|perlindungan\s+saksi)\b", re.IGNORECASE),
    ),
    "CONFIDENTIAL_ATTACHMENT": (
        "HIGH",
        re.compile(r"\b(?:lampiran\s+rahasia|dokumen\s+rahasia|tertutup\s+untuk\s+umum)\b", re.IGNORECASE),
    ),
}


def scan_text_for_privacy_risks(text: str) -> dict[str, object]:
    """Scan extracted text for potential PII and publication-risk indicators."""
    detected_categories: list[str] = []
    highest_risk = "NONE_DETECTED"
    risk_rank = {"NONE_DETECTED": 0, "LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
    total_matches = 0

    for category, (severity, pattern) in PRIVACY_PATTERNS.items():
        matches = pattern.findall(text)
        if matches:
            detected_categories.append(category)
            total_matches += len(matches)
            if risk_rank[severity] > risk_rank[highest_risk]:
                highest_risk = severity

    return {
        "flags_detected": total_matches,
        "flag_categories": detected_categories,
        "risk_level": highest_risk,
    }


def screen_document_privacy(
    conn: sqlite3.Connection,
    corpus_document_id: str,
    text_override: str | None = None,
    actor_id: str = "privacy_risk_scanner",
) -> dict[str, object]:
    """Run preliminary privacy screening and enforce mandatory human review."""
    doc = conn.execute(
        "SELECT * FROM corpus_documents WHERE corpus_document_id = ?",
        (corpus_document_id,),
    ).fetchone()
    if doc is None:
        raise KeyError(f"Document not found: {corpus_document_id}")

    if text_override is not None:
        text = text_override
    else:
        path = Path(doc["local_storage_path"])
        text = ""
        if path.is_file():
            try:
                reader = PdfReader(str(path), strict=False)
                if not reader.is_encrypted:
                    text = "\n".join((p.extract_text() or "") for p in reader.pages)
            except Exception:
                text = ""

    scan = scan_text_for_privacy_risks(text)
    flags_count = int(scan["flags_detected"])
    categories = list(scan["flag_categories"])
    risk_level = str(scan["risk_level"])

    if flags_count > 0:
        screening_status = "FLAGGED_FOR_REVIEW"
        quarantined = 1
        new_proc_status = "QUARANTINED"
    else:
        # Automated scan cannot establish safety to publish; human review still required
        screening_status = "HUMAN_REVIEW_REQUIRED"
        quarantined = 0
        new_proc_status = "SCREENED"

    screening_id = f"PRIV-{uuid.uuid4().hex[:12].upper()}"
    now = utc_now_iso()

    with transaction(conn):
        conn.execute(
            """
            INSERT INTO privacy_screenings (
                screening_id, corpus_document_id, screening_status,
                flags_detected, flag_categories, risk_level,
                requires_human_review, quarantined, screened_at, scanner_version
            ) VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?)
            """,
            (
                screening_id,
                corpus_document_id,
                screening_status,
                flags_count,
                json.dumps(categories),
                risk_level,
                quarantined,
                now,
                SCANNER_VERSION,
            ),
        )
        conn.execute(
            """
            UPDATE corpus_documents
            SET privacy_review_status = ?, processing_status = ?, updated_at = ?
            WHERE corpus_document_id = ?
            """,
            (screening_status, new_proc_status, now, corpus_document_id),
        )
        log_audit(
            conn,
            actor_id=actor_id,
            action="PRIVACY_SCREENING",
            entity_type="DOCUMENT",
            entity_id=corpus_document_id,
            previous_state={"privacy_review_status": doc["privacy_review_status"]},
            new_state={
                "privacy_review_status": screening_status,
                "flags_detected": flags_count,
                "risk_level": risk_level,
                "quarantined": bool(quarantined),
            },
            details=f"Categories: {categories}; human review required",
        )

    return {
        "screening_id": screening_id,
        "corpus_document_id": corpus_document_id,
        "screening_status": screening_status,
        "flags_detected": flags_count,
        "flag_categories": categories,
        "risk_level": risk_level,
        "requires_human_review": True,
        "quarantined": bool(quarantined),
    }
