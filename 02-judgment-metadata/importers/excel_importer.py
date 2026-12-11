"""Controlled Excel importer that preserves original workbooks."""

import datetime as dt
import uuid
from pathlib import Path
from typing import Any, Dict, List

import openpyxl

from importers.csv_importer import ImportManifest, _sha256
from importers.import_mapping import FieldMappingRule, apply_mapping_to_row, validate_import_mapping


def import_excel_sheet(
    workbook_path: str | Path,
    sheet_name: str,
    rules: List[FieldMappingRule],
    source_name: str,
    mapping_version: str = "1.0.0",
) -> tuple[List[Dict[str, Any]], ImportManifest]:
    """
    Import rows from a specific Excel sheet after validating mapping rules.
    Read-only: never modifies or deletes the original workbook.
    """
    val = validate_import_mapping(rules)
    if not val.is_valid:
        raise ValueError(f"Import mapping validation failed: {val.errors}")

    path = Path(workbook_path)
    src_hash = _sha256(path)
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    records: List[Dict[str, Any]] = []
    rejected_reasons: List[str] = []
    total = 0

    try:
        if sheet_name not in wb.sheetnames:
            raise ValueError(f"Sheet '{sheet_name}' not found in {path.name}")
        ws = wb[sheet_name]
        rows_iter = ws.iter_rows(values_only=True)
        headers = next(rows_iter, None)
        if headers is None:
            raise ValueError(f"Sheet '{sheet_name}' has no header row")
        col_names = [str(h).strip() if h is not None else f"UNNAMED_{i}" for i, h in enumerate(headers)]

        for row_idx, values in enumerate(rows_iter, start=1):
            total += 1
            row_dict = {col_names[i]: (values[i] if i < len(values) else None) for i in range(len(col_names))}
            flat = apply_mapping_to_row(row_dict, rules)
            if not flat:
                rejected_reasons.append(f"Row {row_idx}: no mappable non-empty fields")
                continue

            doc_id = flat.get("source_document_id") or f"XLSX-{sheet_name}-ROW-{row_idx}"
            src_id = flat.get("source_identifier") or f"{path.name}:{sheet_name}:row:{row_idx}"
            rec = {
                "metadata_id": f"META-{uuid.uuid4().hex[:12].upper()}",
                "judgment_id": flat.get("judgment_id") or f"JDG-{doc_id}",
                "source_identifier": src_id,
                "source_document_id": doc_id,
                "canonical_record_id": f"CAN-{doc_id}",
                "metadata_schema_version": "1.0.0",
                "court_information": {
                    "court_name_original": flat.get("court_information.court_name_original"),
                    "court_name_normalised": flat.get("court_information.court_name_normalised"),
                    "court_level": flat.get("court_information.court_level", "UNMAPPED"),
                    "jurisdiction": flat.get("court_information.jurisdiction", "UNMAPPED"),
                    "chamber_or_specialised_court": None,
                    "court_location": None,
                },
                "case_information": {
                    "case_number_original": flat.get("case_information.case_number_original"),
                    "case_number_normalised": flat.get("case_information.case_number_normalised"),
                    "case_type_original": flat.get("case_information.case_type_original"),
                    "case_type_normalised": flat.get("case_information.case_type_normalised", "UNMAPPED"),
                    "case_category": flat.get("case_information.case_category"),
                    "procedural_stage": None,
                    "related_case_identifier": None,
                },
                "decision_information": {
                    "judgment_date": flat.get("decision_information.judgment_date"),
                    "judgment_date_original": flat.get("decision_information.judgment_date_original"),
                    "registration_date": None,
                    "decision_type": None,
                    "disposition": flat.get("decision_information.disposition"),
                    "decision_status": flat.get("decision_information.decision_status"),
                    "finality_status": None,
                },
                "provenance": {
                    "source_url": flat.get("provenance.source_url"),
                    "source_name": source_name,
                    "retrieval_timestamp": now,
                    "extraction_method": "legacy_excel_import",
                    "extraction_tool": "excel_importer",
                    "extraction_version": mapping_version,
                    "source_hash": src_hash,
                    "transformation_history": [
                        {"timestamp": now, "action": "IMPORTED_EXCEL", "actor": "JPAIS-IJC-META-003", "details": f"{sheet_name} row {row_idx}"}
                    ],
                },
                "field_provenance": [
                    {
                        "field_name": k,
                        "value": v,
                        "source_document_id": doc_id,
                        "source_location": {"sheet": sheet_name, "row": row_idx},
                        "extraction_method": "legacy_excel_import",
                        "confidence": 0.90,
                        "confidence_reason": "Imported from structured Excel sheet with validated mapping",
                        "verification_status": "UNVERIFIED_MACHINE",
                    }
                    for k, v in flat.items()
                    if v is not None
                ],
                "quality_and_verification": {
                    "field_completeness": 0.5,
                    "extraction_confidence": 0.90,
                    "validation_status": "PENDING",
                    "human_review_status": "EXTRACTED",
                    "reviewer_role": None,
                    "review_timestamp": None,
                    "discrepancy_notes": None,
                },
                "classification_and_access": {
                    "data_classification": "INTERNAL",
                    "privacy_review_status": "PENDING_PRIVACY_REVIEW",
                    "publication_eligibility": "INTERNAL_ONLY",
                    "release_approval_reference": None,
                },
            }
            records.append(rec)
    finally:
        wb.close()

    manifest = ImportManifest(
        batch_id=f"IMP-{uuid.uuid4().hex[:10].upper()}",
        source_file=str(path),
        source_hash=src_hash,
        sheet_name=sheet_name,
        mapping_version=mapping_version,
        imported_at=now,
        total_rows_inspected=total,
        imported_record_count=len(records),
        rejected_record_count=len(rejected_reasons),
        rejected_reasons=rejected_reasons,
    )
    return records, manifest
