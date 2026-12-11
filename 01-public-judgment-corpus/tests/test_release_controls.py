"""Tests for provenance gating, restricted export exclusion, manifests, and synthetic isolation."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Callable

from collectors.local_file_importer import import_local_pdf
from processing.pdf_inspector import inspect_pdf, record_pdf_inspection
from processing.privacy_risk_scanner import screen_document_privacy
from services.corpus_registry import record_human_review
from services.export_service import export_corpus
from services.release_gate import approve_for_release, check_eligibility_for_next_gate
from validation.validate_release import validate_export_manifest


def test_missing_provenance_blocks_eligibility(
    db_conn: sqlite3.Connection,
    synthetic_source: str,
    tmp_path: Path,
    make_text_pdf: Callable[[str, str], Path],
) -> None:
    """Test 10: Missing or unverified provenance blocks document eligibility."""
    pdf = make_text_pdf("no_url_prov.pdf", "Putusan Sintetis Tanpa URL Sumber")
    res = import_local_pdf(
        db_conn,
        source_file=pdf,
        originals_dir=tmp_path / "originals",
        source_id=synthetic_source,
        operator_id="op_1",
        source_url=None,
        is_synthetic=True,
    )
    doc_id = res["corpus_document_id"]
    record_pdf_inspection(db_conn, doc_id, inspect_pdf(res["local_storage_path"]))

    # Delete provenance record to simulate missing provenance
    db_conn.execute("DELETE FROM provenance_records WHERE corpus_document_id = ?", (doc_id,))
    db_conn.commit()

    eligible, reasons = check_eligibility_for_next_gate(db_conn, doc_id)
    assert eligible is False
    assert any("Missing provenance" in r for r in reasons)


def test_restricted_documents_cannot_enter_public_exports_and_manifest_valid(
    db_conn: sqlite3.Connection,
    synthetic_source: str,
    tmp_path: Path,
    make_text_pdf: Callable[[str, str], Path],
) -> None:
    """Tests 13, 18, 20: Restricted docs excluded from export; manifest complete; synthetic tagged."""
    # 1. Eligible synthetic document
    clean_pdf = make_text_pdf("clean_syn.pdf", "Putusan Sintetis Nomor 12/PDT/2026/SYN tanpa data pribadi.")
    r_clean = import_local_pdf(
        db_conn,
        source_file=clean_pdf,
        originals_dir=tmp_path / "originals",
        source_id=synthetic_source,
        operator_id="op_1",
        source_url="https://putusan-synthetic.local/12",
        is_synthetic=True,
    )
    clean_id = r_clean["corpus_document_id"]
    record_pdf_inspection(db_conn, clean_id, inspect_pdf(r_clean["local_storage_path"]))
    screen_document_privacy(db_conn, clean_id)

    # Human reviewer clears privacy and approves for next gate
    db_conn.execute(
        "UPDATE corpus_documents SET privacy_review_status = 'REVIEWED_ELIGIBLE_FOR_NEXT_GATE' WHERE corpus_document_id = ?",
        (clean_id,),
    )
    db_conn.commit()
    record_human_review(
        db_conn,
        target_type="PRIVACY",
        target_id=clean_id,
        reviewer_id="human_rev_1",
        reviewer_role="Privacy Reviewer",
        decision="APPROVED",
        rationale="Synthetic test document verified free of real PII",
    )
    approve_for_release(
        db_conn,
        corpus_document_id=clean_id,
        reviewer_id="human_rev_1",
        reviewer_role="Release Gate Reviewer",
        rationale="Approved for S0_SYNTHETIC downstream testing",
    )

    # 2. Restricted document (must NOT appear in export)
    rest_pdf = make_text_pdf("restricted_syn.pdf", "NIK: 3201012345678901 Anak di bawah umur")
    r_rest = import_local_pdf(
        db_conn,
        source_file=rest_pdf,
        originals_dir=tmp_path / "originals",
        source_id=synthetic_source,
        operator_id="op_1",
        source_url="https://putusan-synthetic.local/restricted",
        is_synthetic=True,
    )
    rest_id = r_rest["corpus_document_id"]
    record_pdf_inspection(db_conn, rest_id, inspect_pdf(r_rest["local_storage_path"]))
    screen_document_privacy(db_conn, rest_id)
    db_conn.execute(
        "UPDATE corpus_documents SET classification = 'RESTRICTED', privacy_review_status = 'REVIEWED_RESTRICTED', release_status = 'RESTRICTED_NO_EXPORT' WHERE corpus_document_id = ?",
        (rest_id,),
    )
    db_conn.commit()

    # Export
    exp = export_corpus(
        db_conn,
        output_dir=tmp_path / "exports",
        approval_reference="REV-SYN-001",
        classification="S0_SYNTHETIC",
        include_synthetic_only=True,
    )
    manifest = exp["manifest"]
    ok_manifest, manifest_errs = validate_export_manifest(manifest)
    assert ok_manifest is True, manifest_errs
    assert manifest["record_count"] == 1

    csv_text = Path(exp["files"]["csv"]).read_text(encoding="utf-8")
    assert clean_id in csv_text
    assert rest_id not in csv_text

    # Test 20: Synthetic records are explicitly distinguishable from real records
    assert clean_id.startswith("CORPUS-SYN-")
    row = db_conn.execute(
        "SELECT is_synthetic, classification FROM corpus_documents WHERE corpus_document_id = ?",
        (clean_id,),
    ).fetchone()
    assert row["is_synthetic"] == 1
    assert row["classification"] == "S0_SYNTHETIC"
