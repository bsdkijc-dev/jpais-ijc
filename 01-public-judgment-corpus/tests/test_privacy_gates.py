"""Tests for mandatory privacy screening and human review gates."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Callable

import pytest

from collectors.local_file_importer import import_local_pdf
from processing.pdf_inspector import inspect_pdf, record_pdf_inspection
from processing.privacy_risk_scanner import screen_document_privacy
from services.release_gate import approve_for_release, check_eligibility_for_next_gate


def test_unscreened_document_cannot_be_released(
    db_conn: sqlite3.Connection,
    synthetic_source: str,
    tmp_path: Path,
    make_text_pdf: Callable[[str, str], Path],
) -> None:
    """Test 11: Unscreened document is blocked from release / Agent 003 eligibility."""
    pdf = make_text_pdf("unscreened.pdf", "Putusan Sintetis Tanpa Screening")
    res = import_local_pdf(
        db_conn,
        source_file=pdf,
        originals_dir=tmp_path / "originals",
        source_id=synthetic_source,
        operator_id="op_1",
        source_url="https://putusan-synthetic.local/unscreened",
        is_synthetic=True,
    )
    doc_id = res["corpus_document_id"]
    record_pdf_inspection(db_conn, doc_id, inspect_pdf(res["local_storage_path"]))

    eligible, reasons = check_eligibility_for_next_gate(db_conn, doc_id)
    assert eligible is False
    assert any("NOT_SCREENED" in r for r in reasons)

    with pytest.raises(PermissionError, match="Release gate blocked"):
        approve_for_release(
            db_conn,
            corpus_document_id=doc_id,
            reviewer_id="rev_1",
            reviewer_role="Privacy Officer",
            rationale="Attempted release without screening",
        )


def test_privacy_flags_trigger_human_review(
    db_conn: sqlite3.Connection,
    synthetic_source: str,
    tmp_path: Path,
    make_text_pdf: Callable[[str, str], Path],
) -> None:
    """Test 12: PII / sensitive indicators trigger FLAGGED_FOR_REVIEW, quarantine, and human review."""
    sensitive_text = (
        "Putusan Sintetis\n"
        "NIK: 3171012345678901\n"
        "Alamat: Jl. Merdeka Selatan No. 12 RT 01 / RW 02\n"
        "Telp: 081234567890 Email: test.synthetic@example.local\n"
        "Melibatkan anak di bawah umur dan saksi pelapor LPSK."
    )
    pdf = make_text_pdf("sensitive_synthetic.pdf", sensitive_text)
    res = import_local_pdf(
        db_conn,
        source_file=pdf,
        originals_dir=tmp_path / "originals",
        source_id=synthetic_source,
        operator_id="op_1",
        source_url="https://putusan-synthetic.local/sensitive",
        is_synthetic=True,
    )
    doc_id = res["corpus_document_id"]
    screen_res = screen_document_privacy(db_conn, doc_id)

    assert screen_res["screening_status"] == "FLAGGED_FOR_REVIEW"
    assert screen_res["requires_human_review"] is True
    assert screen_res["quarantined"] is True
    assert screen_res["risk_level"] == "CRITICAL"
    assert "NATIONAL_ID_NIK" in screen_res["flag_categories"]
    assert "CHILD_OR_MINOR_INFO" in screen_res["flag_categories"]
    assert "PROTECTED_WITNESS" in screen_res["flag_categories"]

    doc_row = db_conn.execute(
        "SELECT privacy_review_status, processing_status FROM corpus_documents WHERE corpus_document_id = ?",
        (doc_id,),
    ).fetchone()
    assert doc_row["privacy_review_status"] == "FLAGGED_FOR_REVIEW"
    assert doc_row["processing_status"] == "QUARANTINED"
