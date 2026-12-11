"""Tests for 3-level duplicate detection and non-deletion policy."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Callable

from collectors.local_file_importer import import_local_pdf
from processing.duplicate_detector import detect_duplicates_for_document


def test_exact_duplicates_are_identified(
    db_conn: sqlite3.Connection,
    synthetic_source: str,
    tmp_path: Path,
    make_text_pdf: Callable[[str, str], Path],
) -> None:
    """Test 7: Exact SHA-256 duplicates are detected at import and in duplicate registry."""
    pdf1 = make_text_pdf("doc_a.pdf", "Putusan Nomor 100/PDT/2026/SYN")
    originals = tmp_path / "originals"

    res1 = import_local_pdf(
        db_conn,
        source_file=pdf1,
        originals_dir=originals,
        source_id=synthetic_source,
        operator_id="op_1",
        source_url="https://putusan-synthetic.local/100",
        is_synthetic=True,
    )
    assert res1["imported"] is True

    # Default import blocks duplicate silently
    res2_blocked = import_local_pdf(
        db_conn,
        source_file=pdf1,
        originals_dir=originals,
        source_id=synthetic_source,
        operator_id="op_1",
        source_url="https://putusan-synthetic.local/100",
        is_synthetic=True,
        allow_duplicate=False,
    )
    assert res2_blocked["status"] == "DUPLICATE_DETECTED"
    assert res2_blocked["existing_corpus_document_id"] == res1["corpus_document_id"]

    # If explicitly registered for review, Level 1 detector links them
    res2_allow = import_local_pdf(
        db_conn,
        source_file=pdf1,
        originals_dir=originals,
        source_id=synthetic_source,
        operator_id="op_1",
        source_url="https://putusan-synthetic.local/100-copy",
        is_synthetic=True,
        allow_duplicate=True,
    )
    findings = detect_duplicates_for_document(db_conn, res2_allow["corpus_document_id"])
    assert len(findings) == 1
    assert findings[0]["detection_method"] == "SHA256_EXACT"
    assert findings[0]["similarity_score"] == 1.0


def test_similarity_candidates_are_not_automatically_deleted(
    db_conn: sqlite3.Connection,
    synthetic_source: str,
    tmp_path: Path,
    make_text_pdf: Callable[[str, str], Path],
) -> None:
    """Test 8: Metadata and content similarity candidates are flagged for review, never deleted."""
    shared_body = "\n".join(
        f"Pertimbangan hukum ayat ke-{i} mengenai sengketa perdata sintetis tahun 2026."
        for i in range(1, 20)
    )
    pdf_a = make_text_pdf("putusan_201_pdt_2026.pdf", shared_body + "\nCatatan versi A.")
    pdf_b = make_text_pdf("putusan_201_pdt_2026_v2.pdf", shared_body + "\nCatatan versi B.")
    originals = tmp_path / "originals"

    r_a = import_local_pdf(
        db_conn,
        source_file=pdf_a,
        originals_dir=originals,
        source_id=synthetic_source,
        operator_id="op_1",
        source_url="https://putusan-synthetic.local/201a",
        court_name="PN Sintetis",
        case_number="201/Pdt.G/2026/PN.Syn",
        judgment_date="2026-05-01",
        is_synthetic=True,
    )
    r_b = import_local_pdf(
        db_conn,
        source_file=pdf_b,
        originals_dir=originals,
        source_id=synthetic_source,
        operator_id="op_1",
        source_url="https://putusan-synthetic.local/201b",
        court_name="PN Sintetis",
        case_number="201/Pdt.G/2026/PN.Syn",
        judgment_date="2026-05-01",
        is_synthetic=True,
    )

    findings = detect_duplicates_for_document(db_conn, r_b["corpus_document_id"])
    assert len(findings) >= 1
    assert findings[0]["review_status"] == "PENDING_HUMAN_REVIEW"

    # Both original files and DB records remain intact
    assert Path(r_a["local_storage_path"]).exists()
    assert Path(r_b["local_storage_path"]).exists()
    count = db_conn.execute("SELECT COUNT(*) FROM corpus_documents").fetchone()[0]
    assert count == 2
