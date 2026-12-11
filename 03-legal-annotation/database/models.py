"""SQLite database connection, initialization, and repository helpers."""

from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class AnnotationDatabase:
    """Manages SQLite persistence for all 20 legal annotation tables."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self.db_path = str(db_path)
        self._conn: sqlite3.Connection | None = None
        if self.db_path == ":memory:":
            self._conn = sqlite3.connect(":memory:", check_same_thread=False)
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA foreign_keys = ON;")
        self.initialize()

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        if self._conn is not None:
            try:
                yield self._conn
                self._conn.commit()
            except Exception:
                self._conn.rollback()
                raise
        else:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()

    def initialize(self) -> None:
        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        with self.connection() as conn:
            conn.executescript(schema_sql)

    def list_tables(self) -> list[str]:
        with self.connection() as conn:
            rows = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            ).fetchall()
        return [row["name"] for row in rows]

    def log_audit(
        self,
        entity_type: str,
        entity_id: str,
        action: str,
        actor_id: str,
        actor_type: str,
        details: dict[str, Any] | None = None,
    ) -> str:
        audit_id = f"AUD-{uuid.uuid4().hex[:12].upper()}"
        with self.connection() as conn:
            conn.execute(
                """
                INSERT INTO audit_logs (audit_id, entity_type, entity_id, action, actor_id, actor_type, details_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    audit_id,
                    entity_type,
                    entity_id,
                    action,
                    actor_id,
                    actor_type,
                    json.dumps(details or {}, ensure_ascii=False),
                    utc_now_iso(),
                ),
            )
        return audit_id

    def save_project(
        self,
        project_id: str,
        project_name: str,
        jurisdiction_domain: str,
        classification: str = "S0_SYNTHETIC",
    ) -> None:
        with self.connection() as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO annotation_projects
                (project_id, project_name, jurisdiction_domain, schema_version, classification, created_at)
                VALUES (?, ?, ?, '1.0', ?, ?)
                """,
                (project_id, project_name, jurisdiction_domain, classification, utc_now_iso()),
            )

    def save_task(
        self,
        task_id: str,
        project_id: str,
        judgment_id: str,
        document_id: str,
        eligibility_status: str,
        privacy_screening_status: str,
        task_status: str = "IN_PROGRESS",
    ) -> None:
        with self.connection() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO annotation_tasks
                (task_id, project_id, judgment_id, document_id, eligibility_status, privacy_screening_status, task_status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    task_id,
                    project_id,
                    judgment_id,
                    document_id,
                    eligibility_status,
                    privacy_screening_status,
                    task_status,
                    utc_now_iso(),
                ),
            )

    def save_passage(self, passage: dict[str, Any]) -> None:
        with self.connection() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO source_passages
                (passage_id, document_id, judgment_id, page_number, section_label, paragraph_identifier,
                 start_character, end_character, source_text, source_text_hash, passage_type,
                 extraction_method, ocr_status, ocr_uncertainty_note, coordinate_limitation, verification_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    passage["passage_id"],
                    passage["document_id"],
                    passage["judgment_id"],
                    passage.get("page_number"),
                    passage["section_label"],
                    passage.get("paragraph_identifier"),
                    passage["start_character"],
                    passage["end_character"],
                    passage["source_text"],
                    passage["source_text_hash"],
                    passage["passage_type"],
                    passage["extraction_method"],
                    passage.get("ocr_status", "NATIVE_TEXT"),
                    passage.get("ocr_uncertainty_note"),
                    passage.get("coordinate_limitation"),
                    passage["verification_status"],
                ),
            )

    def save_annotation(self, record: dict[str, Any], task_id: str | None = None, actor_id: str = "SYSTEM") -> None:
        now = utc_now_iso()
        ann_id = record["annotation_id"]
        with self.connection() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO annotations
                (annotation_id, task_id, judgment_id, schema_version, annotation_version,
                 jurisdiction_domain, annotation_type, semantic_category, classification,
                 content_json, origin, confidence, confidence_level, confidence_basis,
                 review_status, is_analytical_interpretation, original_candidate_json,
                 created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ann_id,
                    task_id,
                    record["judgment_id"],
                    record.get("schema_version", "1.0"),
                    record.get("annotation_version", 1),
                    record.get("jurisdiction_domain", "GENERAL_CIVIL"),
                    record["annotation_type"],
                    record.get("semantic_category", record["annotation_type"]),
                    record.get("classification", "S0_SYNTHETIC"),
                    json.dumps(record["content"], ensure_ascii=False),
                    record["origin"],
                    float(record["confidence"]),
                    record.get("confidence_level", "MODERATE"),
                    record.get("confidence_basis", "Rule-based signal"),
                    record["review_status"],
                    1 if record.get("is_analytical_interpretation") else 0,
                    json.dumps(record.get("original_candidate_output"), ensure_ascii=False)
                    if record.get("original_candidate_output") is not None
                    else None,
                    record.get("created_at", now),
                    now,
                ),
            )
            for ev in record.get("source_evidence", []):
                passage_id = ev.get("passage_id") or f"PSG-{uuid.uuid4().hex[:10].upper()}"
                ev_full = {
                    "passage_id": passage_id,
                    "document_id": ev["document_id"],
                    "judgment_id": ev.get("judgment_id", record["judgment_id"]),
                    "page_number": ev.get("page_number"),
                    "section_label": ev["section_label"],
                    "paragraph_identifier": ev.get("paragraph_identifier"),
                    "start_character": ev.get("start_character", 0) or 0,
                    "end_character": ev.get("end_character", len(ev["source_text"])) or len(ev["source_text"]),
                    "source_text": ev["source_text"],
                    "source_text_hash": ev.get("source_text_hash", ""),
                    "passage_type": ev.get("passage_type", record["annotation_type"]),
                    "extraction_method": ev.get("extraction_method", "RULE_BASED_V1"),
                    "ocr_status": ev.get("ocr_status", "NATIVE_TEXT"),
                    "ocr_uncertainty_note": ev.get("ocr_uncertainty_note"),
                    "coordinate_limitation": ev.get("coordinate_limitation"),
                    "verification_status": ev["verification_status"],
                }
                conn.execute(
                    """
                    INSERT OR REPLACE INTO source_passages
                    (passage_id, document_id, judgment_id, page_number, section_label, paragraph_identifier,
                     start_character, end_character, source_text, source_text_hash, passage_type,
                     extraction_method, ocr_status, ocr_uncertainty_note, coordinate_limitation, verification_status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        ev_full["passage_id"],
                        ev_full["document_id"],
                        ev_full["judgment_id"],
                        ev_full["page_number"],
                        ev_full["section_label"],
                        ev_full["paragraph_identifier"],
                        ev_full["start_character"],
                        ev_full["end_character"],
                        ev_full["source_text"],
                        ev_full["source_text_hash"],
                        ev_full["passage_type"],
                        ev_full["extraction_method"],
                        ev_full["ocr_status"],
                        ev_full["ocr_uncertainty_note"],
                        ev_full["coordinate_limitation"],
                        ev_full["verification_status"],
                    ),
                )
                prov_id = f"PRV-{uuid.uuid4().hex[:10].upper()}"
                conn.execute(
                    """
                    INSERT INTO provenance_records
                    (provenance_id, annotation_id, passage_id, document_id, judgment_id,
                     source_text_hash, extraction_method, verified_integrity, recorded_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)
                    """,
                    (
                        prov_id,
                        ann_id,
                        passage_id,
                        ev_full["document_id"],
                        ev_full["judgment_id"],
                        ev_full["source_text_hash"],
                        ev_full["extraction_method"],
                        now,
                    ),
                )
        self.log_audit("ANNOTATION", ann_id, "SAVE_ANNOTATION", actor_id, "SYSTEM", {"review_status": record["review_status"]})

    def get_annotation(self, annotation_id: str) -> dict[str, Any] | None:
        with self.connection() as conn:
            row = conn.execute("SELECT * FROM annotations WHERE annotation_id = ?", (annotation_id,)).fetchone()
            if not row:
                return None
            return dict(row)

    def list_annotations(self, judgment_id: str | None = None, review_status: str | None = None) -> list[dict[str, Any]]:
        query = "SELECT * FROM annotations WHERE 1=1"
        params: list[Any] = []
        if judgment_id:
            query += " AND judgment_id = ?"
            params.append(judgment_id)
        if review_status:
            query += " AND review_status = ?"
            params.append(review_status)
        query += " ORDER BY created_at ASC"
        with self.connection() as conn:
            rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]
