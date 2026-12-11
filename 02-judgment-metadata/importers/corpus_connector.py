"""Upstream connector from 01-public-judgment-corpus (Agent 002) to 02-judgment-metadata (Agent 003).

Strictly consumes ONLY records with release_status = 'ELIGIBLE_FOR_METADATA_EXTRACTION'
(or 'APPROVED_FOR_RELEASE'), valid SHA-256 integrity, and non-restricted classification.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

ELIGIBLE_RELEASE_STATUSES = ("ELIGIBLE_FOR_METADATA_EXTRACTION", "APPROVED_FOR_RELEASE")
BLOCKED_CLASSIFICATIONS = {"RESTRICTED", "CONFIDENTIAL_QUARANTINE"}
BLOCKED_PRIVACY_STATUSES = {
    "NOT_SCREENED",
    "SCREENING_IN_PROGRESS",
    "FLAGGED_FOR_REVIEW",
    "HUMAN_REVIEW_REQUIRED",
    "REVIEWED_RESTRICTED",
    "REJECTED_FOR_RELEASE",
}


def fetch_eligible_corpus_documents(corpus_db_path: str | Path) -> list[dict[str, Any]]:
    """Query 01-public-judgment-corpus SQLite DB and return only extraction-eligible records."""
    db_path = Path(corpus_db_path)
    if not db_path.is_file():
        raise FileNotFoundError(f"Upstream corpus database not found: {db_path}")

    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            """
            SELECT * FROM corpus_documents
            WHERE release_status IN ('ELIGIBLE_FOR_METADATA_EXTRACTION', 'APPROVED_FOR_RELEASE')
              AND document_integrity_status = 'VALID'
            ORDER BY corpus_document_id ASC
            """
        ).fetchall()

        eligible: list[dict[str, Any]] = []
        for row in rows:
            if row["classification"] in BLOCKED_CLASSIFICATIONS:
                continue
            if row["privacy_review_status"] in BLOCKED_PRIVACY_STATUSES:
                continue
            eligible.append(dict(row))
        return eligible
    finally:
        conn.close()
