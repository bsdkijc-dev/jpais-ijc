"""Tests for 01-public-judgment-corpus -> 02-judgment-metadata connector."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from importers.corpus_connector import fetch_eligible_corpus_documents


def test_corpus_connector_filters_only_eligible_records(tmp_path: Path) -> None:
    db_path = tmp_path / "corpus.db"
    conn = sqlite3.connect(str(db_path))
    conn.execute(
        """
        CREATE TABLE corpus_documents (
            corpus_document_id TEXT PRIMARY KEY,
            source_id TEXT,
            original_filename TEXT,
            local_storage_path TEXT,
            sha256 TEXT,
            document_integrity_status TEXT,
            classification TEXT,
            privacy_review_status TEXT,
            release_status TEXT,
            is_synthetic INTEGER
        )
        """
    )
    rows = [
        ("CORPUS-SYN-001", "SRC-SYN-MA-001", "ok.pdf", "/tmp/ok.pdf", "a" * 64, "VALID", "S0_SYNTHETIC", "REVIEWED_ELIGIBLE_FOR_NEXT_GATE", "ELIGIBLE_FOR_METADATA_EXTRACTION", 1),
        ("CORPUS-SYN-002", "SRC-SYN-MA-001", "pii.pdf", "/tmp/pii.pdf", "b" * 64, "VALID", "RESTRICTED", "REVIEWED_RESTRICTED", "RESTRICTED_NO_EXPORT", 1),
        ("CORPUS-SYN-003", "SRC-SYN-MA-001", "unscreened.pdf", "/tmp/u.pdf", "c" * 64, "VALID", "S0_SYNTHETIC", "NOT_SCREENED", "NOT_APPROVED", 1),
        ("CORPUS-SYN-004", "SRC-SYN-MA-001", "corrupt.pdf", "/tmp/c.pdf", "d" * 64, "CORRUPTED", "S0_SYNTHETIC", "REVIEWED_ELIGIBLE_FOR_NEXT_GATE", "ELIGIBLE_FOR_METADATA_EXTRACTION", 1),
    ]
    conn.executemany("INSERT INTO corpus_documents VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", rows)
    conn.commit()
    conn.close()

    eligible = fetch_eligible_corpus_documents(db_path)
    assert len(eligible) == 1
    assert eligible[0]["corpus_document_id"] == "CORPUS-SYN-001"
