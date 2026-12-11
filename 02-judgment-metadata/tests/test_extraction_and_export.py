"""Tests for PDF extraction, corrupted/scanned/empty PDFs, and restricted data export blocking."""

import copy
import json
from pathlib import Path

import pypdf
from reportlab.pdfgen import canvas

from database.models import init_database
from extraction.metadata_candidate_extractor import extract_metadata_candidates
from extraction.pdf_text_extractor import extract_pdf_text
from services.export_service import export_metadata
from services.metadata_registry import MetadataRegistryService
from validation.validate_metadata import validate_metadata_record

EXAMPLE_PATH = Path(__file__).resolve().parent.parent / "examples" / "synthetic_judgment_metadata.json"


def test_corrupted_pdf_extraction(tmp_path):
    bad_pdf = tmp_path / "corrupted.pdf"
    bad_pdf.write_bytes(b"NOT A REAL PDF FILE CONTENT")
    res = extract_pdf_text(bad_pdf, "DOC-CORRUPT")
    assert res.extraction_status == "FAILED"
    assert "Corrupted or unreadable PDF" in (res.error_message or "")


def test_empty_pdf_text_extraction(tmp_path):
    empty_pdf = tmp_path / "empty.pdf"
    writer = pypdf.PdfWriter()
    writer.add_blank_page(width=200, height=200)
    with open(empty_pdf, "wb") as f:
        writer.write(f)
    res = extract_pdf_text(empty_pdf, "DOC-EMPTY")
    assert res.extraction_status == "EMPTY"


def test_scanned_pdf_detection(tmp_path):
    from PIL import Image

    img_path = tmp_path / "scan.png"
    Image.new("RGB", (50, 50), color="white").save(img_path)

    scan_pdf = tmp_path / "scanned.pdf"
    c = canvas.Canvas(str(scan_pdf))
    c.drawImage(str(img_path), 10, 10, width=40, height=40)
    c.showPage()
    c.save()

    res = extract_pdf_text(scan_pdf, "DOC-SCAN")
    assert res.extraction_status == "SCANNED_NEEDS_OCR"
    assert res.ocr_status == "PENDING_OCR"


def test_synthetic_pdf_end_to_end_extraction_and_validation(tmp_path):
    pdf_path = tmp_path / "synthetic_judgment.pdf"
    c = canvas.Canvas(str(pdf_path))
    c.drawString(72, 750, "PUTUSAN")
    c.drawString(72, 730, "Nomor 555/Pdt.G/2024/PN Jkt.Pst")
    c.drawString(72, 710, "Pengadilan Negeri Jakarta Pusat")
    c.drawString(72, 690, "Diputuskan pada tanggal 10 September 2024")
    c.drawString(72, 670, "Memperhatikan Undang-Undang Nomor 48 Tahun 2009")
    c.showPage()
    c.save()

    pdf_res = extract_pdf_text(pdf_path, "SYNTH-PDF-001")
    assert pdf_res.extraction_status == "EXTRACTED"
    candidate = extract_metadata_candidates(
        pdf_res,
        source_identifier="SYNTH-SRC-PDF-001",
        source_name="SYNTHETIC_PDF_TEST",
        source_url="https://example.invalid/synth.pdf",
        data_classification="SYNTHETIC_DEMO",
    )
    val = validate_metadata_record(candidate)
    assert val.is_valid, f"Validation errors: {val.errors}"
    assert candidate["case_information"]["case_number_normalised"] == "555/Pdt.G/2024/PN Jkt.Pst"
    assert candidate["court_information"]["court_name_normalised"] == "Pengadilan Negeri Jakarta Pusat"
    assert candidate["decision_information"]["judgment_date"] == "2024-09-10"
    assert "Undang-Undang Nomor 48 Tahun 2009" in candidate["legal_reference_fields"]["legislation_references"]


def test_restricted_data_cannot_enter_public_export(tmp_path):
    db_path = tmp_path / "export_test.db"
    conn = init_database(db_path)
    reg = MetadataRegistryService(conn)

    restricted = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    restricted["metadata_id"] = "META-RESTRICTED-01"
    restricted["judgment_id"] = "JDG-RESTRICTED-01"
    restricted["source_identifier"] = "SRC-RESTRICTED-01"
    restricted["source_document_id"] = "DOC-RESTRICTED-01"
    restricted["canonical_record_id"] = "CAN-RESTRICTED-01"
    restricted["field_provenance"][0]["source_document_id"] = "DOC-RESTRICTED-01"
    restricted["quality_and_verification"]["human_review_status"] = "APPROVED_FOR_DOWNSTREAM_USE"
    restricted["quality_and_verification"]["reviewer_role"] = "LEAD_REVIEWER"
    restricted["quality_and_verification"]["review_timestamp"] = "2026-12-11T03:00:00Z"
    restricted["classification_and_access"]["data_classification"] = "RESTRICTED"
    restricted["classification_and_access"]["publication_eligibility"] = "RESTRICTED_DO_NOT_PUBLISH"

    public_ok = copy.deepcopy(restricted)
    public_ok["metadata_id"] = "META-PUBLIC-01"
    public_ok["judgment_id"] = "JDG-PUBLIC-01"
    public_ok["source_identifier"] = "SRC-PUBLIC-01"
    public_ok["source_document_id"] = "DOC-PUBLIC-01"
    public_ok["canonical_record_id"] = "CAN-PUBLIC-01"
    public_ok["field_provenance"][0]["source_document_id"] = "DOC-PUBLIC-01"
    public_ok["classification_and_access"]["data_classification"] = "PUBLIC"
    public_ok["classification_and_access"]["publication_eligibility"] = "ELIGIBLE_PUBLIC"

    reg.register_record(restricted)
    reg.register_record(public_ok)

    out_dir = tmp_path / "exports"
    manifest = export_metadata(conn, out_dir, "approved_public", approval_reference="APP-2026-001")
    assert manifest.record_count == 1
    exported_json = json.loads((out_dir / "approved_public_metadata.json").read_text(encoding="utf-8"))
    assert len(exported_json) == 1
    assert exported_json[0]["metadata_id"] == "META-PUBLIC-01"
    conn.close()
