"""SQLite metadata registry service."""

import datetime as dt
import json
import sqlite3
from typing import Any, Dict, List, Optional

from services.provenance_service import write_audit_log
from validation.validate_metadata import validate_metadata_record


class MetadataRegistryService:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def register_record(self, record: Dict[str, Any], actor: str = "JPAIS-IJC-META-003") -> None:
        """Persist a canonical metadata record, source reference, field provenance, and audit log."""
        val_res = validate_metadata_record(record)
        now = dt.datetime.now(dt.timezone.utc).isoformat()
        prov = record["provenance"]
        court = record.get("court_information", {})
        case = record.get("case_information", {})
        dec = record.get("decision_information", {})
        doc = record.get("document_information", {})
        qv = record["quality_and_verification"]
        cls = record["classification_and_access"]

        with self.conn:
            self.conn.execute(
                """
                INSERT OR IGNORE INTO source_references (
                    source_document_id, source_identifier, source_name, source_url,
                    source_hash, retrieval_timestamp, file_format, is_immutable
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 1)
                """,
                (
                    record["source_document_id"],
                    record["source_identifier"],
                    prov["source_name"],
                    prov.get("source_url"),
                    prov.get("source_hash"),
                    prov["retrieval_timestamp"],
                    doc.get("file_format"),
                ),
            )

            self.conn.execute(
                """
                INSERT INTO judgment_metadata (
                    metadata_id, judgment_id, source_identifier, source_document_id,
                    canonical_record_id, metadata_schema_version,
                    court_name_original, court_name_normalised, court_level, jurisdiction,
                    case_number_original, case_number_normalised, case_type_original,
                    case_type_normalised, case_category,
                    judgment_date, judgment_date_original, decision_type, disposition, decision_status,
                    document_title, page_count, source_document_hash, extraction_status, ocr_status,
                    field_completeness, extraction_confidence, validation_status, human_review_status,
                    reviewer_role, review_timestamp,
                    data_classification, privacy_review_status, publication_eligibility,
                    release_approval_reference, raw_record_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record["metadata_id"],
                    record["judgment_id"],
                    record["source_identifier"],
                    record["source_document_id"],
                    record["canonical_record_id"],
                    record["metadata_schema_version"],
                    court.get("court_name_original"),
                    court.get("court_name_normalised"),
                    court.get("court_level", "UNMAPPED"),
                    court.get("jurisdiction", "UNMAPPED"),
                    case.get("case_number_original"),
                    case.get("case_number_normalised"),
                    case.get("case_type_original"),
                    case.get("case_type_normalised", "UNMAPPED"),
                    case.get("case_category"),
                    dec.get("judgment_date"),
                    dec.get("judgment_date_original"),
                    dec.get("decision_type"),
                    dec.get("disposition"),
                    dec.get("decision_status"),
                    doc.get("document_title"),
                    doc.get("page_count"),
                    doc.get("source_document_hash"),
                    doc.get("extraction_status"),
                    doc.get("OCR_status"),
                    qv.get("field_completeness", 0.0),
                    qv.get("extraction_confidence", 0.0),
                    "VALID" if val_res.is_valid else "INVALID",
                    qv.get("human_review_status", "EXTRACTED"),
                    qv.get("reviewer_role"),
                    qv.get("review_timestamp"),
                    cls.get("data_classification", "INTERNAL"),
                    cls.get("privacy_review_status", "PENDING_PRIVACY_REVIEW"),
                    cls.get("publication_eligibility", "INTERNAL_ONLY"),
                    cls.get("release_approval_reference"),
                    json.dumps(record, ensure_ascii=False),
                    now,
                    now,
                ),
            )

            for fp in record.get("field_provenance", []):
                loc = fp.get("source_location") or {}
                self.conn.execute(
                    """
                    INSERT INTO field_provenance (
                        metadata_id, field_name, source_document_id, page_number, section,
                        sheet_name, row_number, extraction_method, confidence, confidence_reason,
                        verification_status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        record["metadata_id"],
                        fp["field_name"],
                        fp["source_document_id"],
                        loc.get("page"),
                        loc.get("section"),
                        loc.get("sheet"),
                        loc.get("row"),
                        fp["extraction_method"],
                        fp["confidence"],
                        fp.get("confidence_reason"),
                        fp["verification_status"],
                    ),
                )
                self.conn.execute(
                    """
                    INSERT OR IGNORE INTO metadata_fields (
                        metadata_id, field_name, machine_value, verified_value,
                        is_unavailable, verification_status, updated_at
                    ) VALUES (?, ?, ?, NULL, 0, ?, ?)
                    """,
                    (
                        record["metadata_id"],
                        fp["field_name"],
                        json.dumps(fp.get("value"), ensure_ascii=False),
                        fp["verification_status"],
                        now,
                    ),
                )

            self.conn.execute(
                """
                INSERT INTO validation_results (metadata_id, is_valid, errors_json, warnings_json, validated_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    record["metadata_id"],
                    1 if val_res.is_valid else 0,
                    json.dumps(val_res.errors),
                    json.dumps(val_res.warnings),
                    now,
                ),
            )

            self.conn.execute(
                """
                INSERT INTO metadata_versions (metadata_id, version_number, snapshot_json, change_reason, changed_by, changed_at)
                VALUES (?, 1, ?, 'Initial registration', ?, ?)
                """,
                (record["metadata_id"], json.dumps(record, ensure_ascii=False), actor, now),
            )

            write_audit_log(
                self.conn,
                entity_type="judgment_metadata",
                entity_id=record["metadata_id"],
                action="REGISTER_METADATA",
                actor=actor,
                details=f"Registered with validation_status={'VALID' if val_res.is_valid else 'INVALID'}",
            )

    def get_record(self, metadata_id: str) -> Optional[Dict[str, Any]]:
        row = self.conn.execute(
            "SELECT raw_record_json FROM judgment_metadata WHERE metadata_id = ?",
            (metadata_id,),
        ).fetchone()
        return json.loads(row["raw_record_json"]) if row else None

    def list_records(self) -> List[Dict[str, Any]]:
        rows = self.conn.execute("SELECT raw_record_json FROM judgment_metadata ORDER BY created_at").fetchall()
        return [json.loads(r["raw_record_json"]) for r in rows]
