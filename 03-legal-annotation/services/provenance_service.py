"""Field-level provenance, SHA-256 integrity, OCR uncertainty, and fabricated-reference detection."""

from __future__ import annotations

import hashlib
from typing import Any


def compute_text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_source_evidence(
    *,
    document_id: str,
    judgment_id: str,
    section_label: str,
    source_text: str,
    start_character: int | None = None,
    end_character: int | None = None,
    page_number: int | None = None,
    paragraph_identifier: str | None = None,
    passage_type: str = "PASSAGE",
    extraction_method: str = "RULE_BASED_V1",
    ocr_status: str = "NATIVE_TEXT",
    ocr_uncertainty_note: str | None = None,
    verification_status: str = "UNVERIFIED_CANDIDATE",
) -> dict[str, Any]:
    limitation = None
    if page_number is None or paragraph_identifier is None:
        limitation = "PAGE_OR_PARAGRAPH_COORDINATES_UNAVAILABLE"

    if ocr_status == "OCR_DERIVED" and not ocr_uncertainty_note:
        ocr_uncertainty_note = "OCR-derived passage; character accuracy unverified."

    return {
        "document_id": document_id,
        "judgment_id": judgment_id,
        "page_number": page_number,
        "section_label": section_label,
        "paragraph_identifier": paragraph_identifier,
        "start_character": start_character,
        "end_character": end_character,
        "source_text": source_text,
        "source_text_hash": compute_text_hash(source_text),
        "passage_type": passage_type,
        "extraction_method": extraction_method,
        "ocr_status": ocr_status,
        "ocr_uncertainty_note": ocr_uncertainty_note,
        "coordinate_limitation": limitation,
        "verification_status": verification_status,
    }


def verify_source_evidence_integrity(
    evidence: dict[str, Any],
    full_document_text: str | None = None,
    total_pages: int | None = None,
) -> tuple[bool, list[str]]:
    errors: list[str] = []
    source_text = evidence.get("source_text", "")
    if not source_text or not source_text.strip():
        errors.append("Empty source_text in source_evidence.")

    expected_hash = evidence.get("source_text_hash")
    if expected_hash:
        actual_hash = compute_text_hash(source_text)
        if expected_hash != actual_hash:
            errors.append("source_text_hash mismatch: passage text has been altered or corrupted.")

    page_num = evidence.get("page_number")
    if page_num is not None:
        if not isinstance(page_num, int) or page_num < 1:
            errors.append(f"Invalid page_number: {page_num}.")
        elif total_pages is not None and page_num > total_pages:
            errors.append(f"Fabricated or out-of-range page_number {page_num} > total_pages {total_pages}.")

    if full_document_text is not None and source_text:
        start = evidence.get("start_character")
        end = evidence.get("end_character")
        if start is not None and end is not None:
            if start < 0 or end > len(full_document_text) or start >= end:
                errors.append(f"Invalid character span [{start}, {end}].")
            elif full_document_text[start:end] != source_text:
                errors.append("Fabricated source reference: source_text does not match document span.")
        elif source_text not in full_document_text:
            errors.append("Fabricated source reference: source_text not found in document.")

    if evidence.get("ocr_status") == "OCR_DERIVED" and not evidence.get("ocr_uncertainty_note"):
        errors.append("OCR_DERIVED passage must carry ocr_uncertainty_note.")

    return (len(errors) == 0, errors)
