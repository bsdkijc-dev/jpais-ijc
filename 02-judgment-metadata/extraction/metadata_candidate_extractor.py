"""Orchestrates candidate extraction from PDFExtractionResult into canonical metadata candidate dict."""

import datetime as dt
import uuid
from typing import Any, Dict, List, Optional

from extraction.case_number_extractor import extract_case_number_candidates
from extraction.court_extractor import extract_court_candidates
from extraction.judgment_date_extractor import extract_judgment_date_candidates
from extraction.legal_reference_extractor import extract_legal_references
from extraction.pdf_text_extractor import PDFExtractionResult
from normalisation.normalise_case_numbers import normalise_case_number
from normalisation.normalise_court_names import normalise_court_name
from normalisation.normalise_dates import normalise_date


def extract_metadata_candidates(
    pdf_result: PDFExtractionResult,
    source_identifier: str,
    source_name: str,
    source_url: Optional[str] = None,
    data_classification: str = "INTERNAL",
) -> Dict[str, Any]:
    """
    Build a candidate canonical metadata record from PDFExtractionResult.
    Preserves field-level provenance and never invents missing fields.
    """
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    metadata_id = f"META-{uuid.uuid4().hex[:12].upper()}"
    judgment_id = f"JDG-{pdf_result.document_id}"
    canonical_record_id = f"CAN-{pdf_result.document_id}"

    case_cands = extract_case_number_candidates(pdf_result.pages)
    date_cands = extract_judgment_date_candidates(pdf_result.pages)
    court_cands = extract_court_candidates(pdf_result.pages)
    legal_refs = extract_legal_references(pdf_result.pages)

    field_provenance: List[Dict[str, Any]] = []

    case_num_orig = case_cands[0].value if case_cands else None
    case_num_norm_res = normalise_case_number(case_num_orig)
    if case_cands:
        c0 = case_cands[0]
        field_provenance.append({
            "field_name": "case_number_original",
            "value": c0.value,
            "source_document_id": pdf_result.document_id,
            "source_location": {"page": c0.page_number, "section": c0.section},
            "extraction_method": c0.extraction_method,
            "confidence": c0.confidence,
            "confidence_reason": c0.confidence_reason,
            "verification_status": "UNVERIFIED_MACHINE",
        })

    court_orig = court_cands[0].value if court_cands else None
    court_norm_res = normalise_court_name(court_orig)
    if court_cands:
        ct0 = court_cands[0]
        field_provenance.append({
            "field_name": "court_name_original",
            "value": ct0.value,
            "source_document_id": pdf_result.document_id,
            "source_location": {"page": ct0.page_number, "section": ct0.section},
            "extraction_method": ct0.extraction_method,
            "confidence": ct0.confidence,
            "confidence_reason": ct0.confidence_reason,
            "verification_status": "UNVERIFIED_MACHINE",
        })

    date_orig = date_cands[0].value if date_cands else None
    date_norm_res = normalise_date(date_orig)
    if date_cands:
        d0 = date_cands[0]
        field_provenance.append({
            "field_name": "judgment_date",
            "value": date_norm_res.iso_date,
            "source_document_id": pdf_result.document_id,
            "source_location": {"page": d0.page_number, "section": d0.section},
            "extraction_method": d0.extraction_method,
            "confidence": d0.confidence if date_norm_res.is_valid else 0.45,
            "confidence_reason": d0.confidence_reason if date_norm_res.is_valid else date_norm_res.notes,
            "verification_status": "UNVERIFIED_MACHINE",
        })

    tracked_fields = [case_num_orig, court_orig, date_norm_res.iso_date, pdf_result.source_document_hash]
    completeness = round(sum(1 for x in tracked_fields if x is not None) / len(tracked_fields), 4)
    avg_conf = (
        round(sum(fp["confidence"] for fp in field_provenance) / len(field_provenance), 4)
        if field_provenance
        else 0.0
    )

    return {
        "metadata_id": metadata_id,
        "judgment_id": judgment_id,
        "source_identifier": source_identifier,
        "source_document_id": pdf_result.document_id,
        "canonical_record_id": canonical_record_id,
        "metadata_schema_version": "1.0.0",
        "court_information": {
            "court_name_original": court_orig,
            "court_name_normalised": court_norm_res.normalised_name,
            "court_level": court_norm_res.court_level,
            "jurisdiction": court_norm_res.jurisdiction,
            "chamber_or_specialised_court": None,
            "court_location": None,
        },
        "case_information": {
            "case_number_original": case_num_orig,
            "case_number_normalised": case_num_norm_res.normalised,
            "case_type_original": None,
            "case_type_normalised": None,
            "case_category": None,
            "procedural_stage": None,
            "related_case_identifier": None,
        },
        "decision_information": {
            "judgment_date": date_norm_res.iso_date,
            "judgment_date_original": date_orig,
            "registration_date": None,
            "decision_type": None,
            "disposition": None,
            "decision_status": None,
            "finality_status": None,
        },
        "judicial_composition": {
            "panel_composition": None,
            "presiding_judge_reference": None,
            "panel_member_references": None,
            "clerk_reference": None,
        },
        "document_information": {
            "document_title": None,
            "document_type": None,
            "language": "id",
            "page_count": pdf_result.page_count,
            "file_format": "application/pdf",
            "source_document_hash": pdf_result.source_document_hash,
            "extraction_status": pdf_result.extraction_status,
            "OCR_status": pdf_result.ocr_status,
        },
        "legal_reference_fields": {
            "legislation_references": [r.value for r in legal_refs if r.ref_type == "LEGISLATION"],
            "legal_issue_candidates": [],
            "precedent_references": [r.value for r in legal_refs if r.ref_type == "PRECEDENT"],
            "cited_decision_identifiers": [],
        },
        "provenance": {
            "source_url": source_url,
            "source_name": source_name,
            "retrieval_timestamp": now,
            "extraction_method": "automated_pdf_pattern_extraction",
            "extraction_tool": pdf_result.extraction_tool,
            "extraction_version": pdf_result.extraction_version,
            "source_hash": pdf_result.source_document_hash,
            "transformation_history": [
                {
                    "timestamp": now,
                    "action": "EXTRACTED",
                    "actor": "JPAIS-IJC-META-003",
                    "details": f"Extracted with status={pdf_result.extraction_status}",
                }
            ],
        },
        "field_provenance": field_provenance,
        "quality_and_verification": {
            "field_completeness": completeness,
            "extraction_confidence": avg_conf,
            "validation_status": "PENDING",
            "human_review_status": "EXTRACTED",
            "reviewer_role": None,
            "review_timestamp": None,
            "discrepancy_notes": pdf_result.error_message,
        },
        "classification_and_access": {
            "data_classification": data_classification,
            "privacy_review_status": "PENDING_PRIVACY_REVIEW",
            "publication_eligibility": "INTERNAL_ONLY" if data_classification != "SYNTHETIC_DEMO" else "SYNTHETIC_ONLY",
            "release_approval_reference": None,
        },
    }
