"""Tests for PDF inspection, corruption rejection, and metadata schema validation."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

import pytest

from collectors.local_file_importer import import_local_pdf
from processing.pdf_inspector import inspect_pdf
from validation.validate_corpus import validate_corpus_record


def test_valid_pdf_is_recognised(
    make_text_pdf: Callable[[str, str], Path],
    make_image_pdf: Callable[[str], Path],
) -> None:
    """Test 4: Valid text PDF and image-only/scanned PDF are accurately classified."""
    text_pdf = make_text_pdf("valid_text.pdf", "Putusan Pengadilan Tinggi Sintetis")
    res_text = inspect_pdf(text_pdf)
    assert res_text.valid_pdf_signature is True
    assert res_text.is_readable is True
    assert res_text.is_corrupted is False
    assert res_text.has_extractable_text is True
    assert res_text.document_type == "TEXT_PDF"

    img_pdf = make_image_pdf("scanned_like.pdf")
    res_img = inspect_pdf(img_pdf)
    assert res_img.valid_pdf_signature is True
    assert res_img.is_readable is True
    assert res_img.is_scan_only is True
    assert res_img.document_type == "SCANNED_PDF"


def test_corrupted_pdf_is_rejected(
    tmp_path: Path,
    db_conn,
    synthetic_source: str,
    make_encrypted_pdf: Callable[[str], Path],
) -> None:
    """Test 5: Corrupted or non-PDF files are rejected by importer and flagged by inspector."""
    bad_pdf = tmp_path / "corrupted.pdf"
    bad_pdf.write_bytes(b"NOT_A_PDF_HEADER_CORRUPTED_BYTES")

    insp = inspect_pdf(bad_pdf)
    assert insp.valid_pdf_signature is False
    assert insp.is_corrupted is True
    assert insp.document_type == "UNKNOWN"

    with pytest.raises(ValueError, match="Invalid PDF"):
        import_local_pdf(
            db_conn,
            source_file=bad_pdf,
            originals_dir=tmp_path / "originals",
            source_id=synthetic_source,
            operator_id="op_1",
            is_synthetic=True,
        )

    broken_sig = tmp_path / "truncated.pdf"
    broken_sig.write_bytes(b"%PDF-1.4\n%%EOF_BROKEN_NO_ROOT")
    insp_broken = inspect_pdf(broken_sig)
    assert insp_broken.is_corrupted is True

    enc_pdf = make_encrypted_pdf("encrypted.pdf")
    insp_enc = inspect_pdf(enc_pdf)
    assert insp_enc.is_encrypted is True
    assert insp_enc.is_readable is False


def test_invalid_metadata_is_rejected() -> None:
    """Test 17: Invalid corpus metadata fails JSON Schema validation."""
    invalid_record = {
        "corpus_document_id": "BAD_ID",
        "source_document_name": "Test",
        "source_id": "INVALID",
        "original_filename": "test.pdf",
        "local_storage_path": "/tmp/test.pdf",
        "file_size_bytes": -5,
        "mime_type": "application/pdf",
        "sha256": "not-a-sha256",
        "imported_at": "2026-12-11T00:00:00Z",
        "import_method": "UNKNOWN_METHOD",
        "document_integrity_status": "VALID",
        "processing_status": "REGISTERED",
        "classification": "S0_SYNTHETIC",
        "privacy_review_status": "NOT_SCREENED",
        "release_status": "NOT_APPROVED",
    }
    ok, errors = validate_corpus_record(invalid_record)
    assert ok is False
    assert len(errors) >= 3
