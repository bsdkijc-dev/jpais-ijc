"""SQLite operational database with 19 tables, foreign keys, indexes, and immutable audit logs."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.models import ClassificationRecord, utc_now_iso


SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS judgments (
    judgment_id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL,
    metadata_id TEXT NOT NULL,
    court_type TEXT,
    case_register_number TEXT,
    is_synthetic INTEGER NOT NULL DEFAULT 0,
    synthetic_banner TEXT,
    source_hash TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS classification_dimensions (
    dimension_id TEXT PRIMARY KEY,
    description TEXT NOT NULL,
    multi_label_allowed INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS taxonomy_concepts (
    concept_id TEXT PRIMARY KEY,
    dimension_id TEXT NOT NULL,
    label TEXT NOT NULL,
    indonesian_label TEXT,
    parent_concept_id TEXT,
    taxonomy_version TEXT NOT NULL,
    approval_status TEXT NOT NULL,
    FOREIGN KEY (dimension_id) REFERENCES classification_dimensions(dimension_id)
);

CREATE TABLE IF NOT EXISTS classification_methods (
    method_id TEXT PRIMARY KEY,
    method_type TEXT NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS classification_rules (
    rule_id TEXT PRIMARY KEY,
    dimension_id TEXT NOT NULL,
    target_concept_id TEXT NOT NULL,
    description TEXT NOT NULL,
    FOREIGN KEY (dimension_id) REFERENCES classification_dimensions(dimension_id)
);

CREATE TABLE IF NOT EXISTS classification_rule_versions (
    rule_version_id TEXT PRIMARY KEY,
    rule_id TEXT NOT NULL,
    version TEXT NOT NULL,
    rule_payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (rule_id) REFERENCES classification_rules(rule_id)
);

CREATE TABLE IF NOT EXISTS model_registry (
    model_id TEXT PRIMARY KEY,
    model_type TEXT NOT NULL,
    version TEXT NOT NULL,
    status TEXT NOT NULL,
    external_api INTEGER NOT NULL DEFAULT 0,
    registered_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS classification_records (
    classification_id TEXT PRIMARY KEY,
    judgment_id TEXT NOT NULL,
    metadata_id TEXT NOT NULL,
    classification_version TEXT NOT NULL,
    classification_dimension TEXT NOT NULL,
    taxonomy_concept_id TEXT NOT NULL,
    predicted_label TEXT NOT NULL,
    original_source_label TEXT,
    classification_method TEXT NOT NULL,
    confidence_score REAL,
    confidence_type TEXT NOT NULL,
    explanation TEXT NOT NULL,
    model_or_rule_version TEXT NOT NULL,
    review_status TEXT NOT NULL,
    review_decision TEXT,
    reviewer_rationale TEXT DEFAULT '',
    epistemic_qualifiers_json TEXT DEFAULT '{}',
    is_synthetic INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (judgment_id) REFERENCES judgments(judgment_id),
    FOREIGN KEY (classification_dimension) REFERENCES classification_dimensions(dimension_id)
);

CREATE TABLE IF NOT EXISTS classification_versions (
    version_record_id INTEGER PRIMARY KEY AUTOINCREMENT,
    classification_id TEXT NOT NULL,
    classification_version TEXT NOT NULL,
    taxonomy_concept_id TEXT NOT NULL,
    predicted_label TEXT NOT NULL,
    review_status TEXT NOT NULL,
    snapshot_json TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    FOREIGN KEY (classification_id) REFERENCES classification_records(classification_id)
);

CREATE TABLE IF NOT EXISTS classification_candidates (
    candidate_id INTEGER PRIMARY KEY AUTOINCREMENT,
    judgment_id TEXT NOT NULL,
    classification_dimension TEXT NOT NULL,
    taxonomy_concept_id TEXT NOT NULL,
    label TEXT NOT NULL,
    method TEXT NOT NULL,
    score REAL NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (judgment_id) REFERENCES judgments(judgment_id)
);

CREATE TABLE IF NOT EXISTS classification_evidence (
    evidence_id TEXT PRIMARY KEY,
    classification_id TEXT NOT NULL,
    judgment_id TEXT NOT NULL,
    document_id TEXT,
    page_number INTEGER,
    section TEXT,
    paragraph_offset INTEGER,
    char_start INTEGER,
    char_end INTEGER,
    passage_text TEXT,
    source_hash TEXT,
    annotation_id TEXT,
    metadata_id TEXT,
    taxonomy_concept_id TEXT,
    extraction_method TEXT NOT NULL,
    verification_status TEXT NOT NULL,
    evidence_role TEXT,
    FOREIGN KEY (classification_id) REFERENCES classification_records(classification_id),
    FOREIGN KEY (judgment_id) REFERENCES judgments(judgment_id)
);

CREATE TABLE IF NOT EXISTS classification_explanations (
    explanation_id TEXT PRIMARY KEY,
    classification_id TEXT NOT NULL,
    proposed_classification TEXT NOT NULL,
    taxonomy_concept_id TEXT NOT NULL,
    method_used TEXT NOT NULL,
    reason TEXT NOT NULL,
    confidence_estimate REAL,
    known_limitations_json TEXT NOT NULL,
    review_status TEXT NOT NULL,
    explanation_json TEXT NOT NULL,
    FOREIGN KEY (classification_id) REFERENCES classification_records(classification_id)
);

CREATE TABLE IF NOT EXISTS alternative_candidates (
    alt_id INTEGER PRIMARY KEY AUTOINCREMENT,
    classification_id TEXT NOT NULL,
    taxonomy_concept_id TEXT NOT NULL,
    label TEXT NOT NULL,
    score REAL NOT NULL,
    method TEXT NOT NULL,
    FOREIGN KEY (classification_id) REFERENCES classification_records(classification_id)
);

CREATE TABLE IF NOT EXISTS human_reviews (
    review_queue_id INTEGER PRIMARY KEY AUTOINCREMENT,
    classification_id TEXT NOT NULL,
    assigned_status TEXT NOT NULL,
    queued_at TEXT NOT NULL,
    FOREIGN KEY (classification_id) REFERENCES classification_records(classification_id)
);

CREATE TABLE IF NOT EXISTS review_decisions (
    review_id TEXT PRIMARY KEY,
    classification_id TEXT NOT NULL,
    reviewer_id TEXT NOT NULL,
    decision TEXT NOT NULL,
    resulting_status TEXT NOT NULL,
    corrected_taxonomy_concept_id TEXT,
    corrected_label TEXT,
    rationale TEXT NOT NULL,
    decided_at TEXT NOT NULL,
    FOREIGN KEY (classification_id) REFERENCES classification_records(classification_id)
);

CREATE TABLE IF NOT EXISTS evaluation_datasets (
    dataset_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    is_synthetic INTEGER NOT NULL DEFAULT 1,
    split_manifest_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS model_evaluations (
    evaluation_id TEXT PRIMARY KEY,
    model_id TEXT NOT NULL,
    dataset_id TEXT NOT NULL,
    sample_size INTEGER NOT NULL,
    is_synthetic INTEGER NOT NULL,
    metrics_json TEXT NOT NULL,
    limitations_json TEXT NOT NULL,
    evaluated_at TEXT NOT NULL,
    FOREIGN KEY (model_id) REFERENCES model_registry(model_id),
    FOREIGN KEY (dataset_id) REFERENCES evaluation_datasets(dataset_id)
);

CREATE TABLE IF NOT EXISTS classification_disagreements (
    disagreement_id INTEGER PRIMARY KEY AUTOINCREMENT,
    judgment_id TEXT NOT NULL,
    classification_dimension TEXT NOT NULL,
    method_a TEXT NOT NULL,
    label_a TEXT NOT NULL,
    method_b TEXT NOT NULL,
    label_b TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    FOREIGN KEY (judgment_id) REFERENCES judgments(judgment_id)
);

CREATE TABLE IF NOT EXISTS audit_logs (
    audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    action TEXT NOT NULL,
    actor_id TEXT NOT NULL,
    details_json TEXT NOT NULL,
    logged_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_cls_judgment ON classification_records(judgment_id);
CREATE INDEX IF NOT EXISTS idx_cls_dimension ON classification_records(classification_dimension);
CREATE INDEX IF NOT EXISTS idx_cls_status ON classification_records(review_status);
CREATE INDEX IF NOT EXISTS idx_cls_concept ON classification_records(taxonomy_concept_id);
CREATE INDEX IF NOT EXISTS idx_evd_cls ON classification_evidence(classification_id);
CREATE INDEX IF NOT EXISTS idx_rev_cls ON review_decisions(classification_id);
CREATE INDEX IF NOT EXISTS idx_audit_entity ON audit_logs(entity_type, entity_id);
"""


DEFAULT_DIMENSIONS = [
    ("legal_domain", "Legal Domain Classification", 1),
    ("case_type", "Case Type Classification", 0),
    ("legal_issue", "Legal Issue Classification", 1),
    ("legal_principle", "Legal Principle and Doctrine Classification", 1),
    ("procedural_stage", "Procedural Stage Classification", 0),
    ("evidence_type", "Evidence Category Classification", 1),
    ("judicial_reasoning", "Judicial Reasoning Classification", 1),
    ("outcome_remedy", "Outcome and Remedy Classification", 1),
]

DEFAULT_METHODS = [
    ("RULE_BASED", "DETERMINISTIC", "Metadata and statutory keyword rule engine"),
    ("TAXONOMY_BASED", "CONTROLLED_VOCAB", "Agent 005 taxonomy exact/synonym/hierarchy matcher"),
    ("ANNOTATION_ASSISTED", "HUMAN_ANNOTATION", "Verified Agent 004 annotation evidence"),
    ("TEXT_ASSISTED", "LOCAL_NLP", "Indonesian normalization, TF-IDF, and BM25 ranking"),
    ("MACHINE_LEARNING", "LOCAL_ML", "Local Multinomial Naive Bayes / baseline classifier"),
    ("HYBRID_FUSION", "ENSEMBLE", "Multi-method ranked candidate fusion"),
]


class ClassificationDatabase:
    """SQLite operational database manager for 05-case-classification."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def initialise(self) -> None:
        with self.connect() as conn:
            conn.executescript(SCHEMA_SQL)
            conn.executemany(
                "INSERT OR IGNORE INTO classification_dimensions (dimension_id, description, multi_label_allowed) VALUES (?, ?, ?)",
                DEFAULT_DIMENSIONS,
            )
            conn.executemany(
                "INSERT OR IGNORE INTO classification_methods (method_id, method_type, description) VALUES (?, ?, ?)",
                DEFAULT_METHODS,
            )
            now = utc_now_iso()
            conn.executemany(
                "INSERT OR IGNORE INTO model_registry (model_id, model_type, version, status, external_api, registered_at) VALUES (?, ?, ?, ?, 0, ?)",
                [
                    ("rule-engine-v1", "RULE_BASED", "1.0.0", "ACTIVE_BASELINE", now),
                    ("taxonomy-matcher-v1", "TAXONOMY_BASED", "1.0.0", "ACTIVE_BASELINE", now),
                    ("bm25-indonesian-v1", "TEXT_ASSISTED", "1.0.0", "ACTIVE_BASELINE", now),
                    ("local-nb-baseline-v1", "MACHINE_LEARNING", "1.0.0", "EXPERIMENTAL_PILOT_ONLY", now),
                ],
            )
            conn.commit()

    def list_tables(self) -> List[str]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            ).fetchall()
            return [r["name"] for r in rows]

    def upsert_judgment(self, judgment: Dict[str, Any]) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO judgments (
                    judgment_id, document_id, metadata_id, court_type,
                    case_register_number, is_synthetic, synthetic_banner, source_hash, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(judgment_id) DO UPDATE SET
                    document_id=excluded.document_id,
                    metadata_id=excluded.metadata_id,
                    court_type=excluded.court_type,
                    case_register_number=excluded.case_register_number,
                    source_hash=excluded.source_hash
                """,
                (
                    judgment["judgment_id"],
                    judgment.get("document_id", f"DOC-{judgment['judgment_id']}"),
                    judgment.get("metadata_id", f"META-{judgment['judgment_id']}"),
                    judgment.get("court_type"),
                    judgment.get("case_register_number"),
                    1 if judgment.get("is_synthetic", False) else 0,
                    judgment.get("synthetic_banner"),
                    judgment.get("source_hash"),
                    judgment.get("created_at", utc_now_iso()),
                ),
            )
            conn.commit()

    def save_classification_record(self, record: ClassificationRecord, actor_id: str = "SYSTEM_ENGINE") -> None:
        with self.connect() as conn:
            # Check if record exists; if so, preserve old version in classification_versions without overwriting history
            existing = conn.execute(
                "SELECT classification_id, classification_version FROM classification_records WHERE classification_id = ?",
                (record.classification_id,),
            ).fetchone()
            if existing is None:
                conn.execute(
                    """
                    INSERT INTO classification_records (
                        classification_id, judgment_id, metadata_id, classification_version,
                        classification_dimension, taxonomy_concept_id, predicted_label,
                        original_source_label, classification_method, confidence_score,
                        confidence_type, explanation, model_or_rule_version, review_status,
                        review_decision, reviewer_rationale, epistemic_qualifiers_json,
                        is_synthetic, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        record.classification_id,
                        record.judgment_id,
                        record.metadata_id,
                        record.classification_version,
                        record.classification_dimension,
                        record.taxonomy_concept_id,
                        record.predicted_label,
                        record.original_source_label,
                        record.classification_method,
                        record.confidence_score,
                        record.confidence_type,
                        record.explanation,
                        record.model_or_rule_version,
                        record.review_status,
                        record.review_decision,
                        record.reviewer_rationale,
                        json.dumps(record.epistemic_qualifiers, ensure_ascii=False),
                        1 if record.is_synthetic else 0,
                        record.created_at,
                        record.updated_at,
                    ),
                )
            else:
                conn.execute(
                    """
                    UPDATE classification_records SET
                        classification_version=?, taxonomy_concept_id=?, predicted_label=?,
                        confidence_score=?, confidence_type=?, explanation=?,
                        model_or_rule_version=?, review_status=?, review_decision=?,
                        reviewer_rationale=?, epistemic_qualifiers_json=?, updated_at=?
                    WHERE classification_id=?
                    """,
                    (
                        record.classification_version,
                        record.taxonomy_concept_id,
                        record.predicted_label,
                        record.confidence_score,
                        record.confidence_type,
                        record.explanation,
                        record.model_or_rule_version,
                        record.review_status,
                        record.review_decision,
                        record.reviewer_rationale,
                        json.dumps(record.epistemic_qualifiers, ensure_ascii=False),
                        record.updated_at,
                        record.classification_id,
                    ),
                )

            # Append immutable version snapshot
            conn.execute(
                """
                INSERT INTO classification_versions (
                    classification_id, classification_version, taxonomy_concept_id,
                    predicted_label, review_status, snapshot_json, recorded_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.classification_id,
                    record.classification_version,
                    record.taxonomy_concept_id,
                    record.predicted_label,
                    record.review_status,
                    json.dumps(record.to_dict(), ensure_ascii=False),
                    utc_now_iso(),
                ),
            )

            # Save evidence items
            for ev in record.supporting_evidence:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO classification_evidence (
                        evidence_id, classification_id, judgment_id, document_id,
                        page_number, section, paragraph_offset, char_start, char_end,
                        passage_text, source_hash, annotation_id, metadata_id,
                        taxonomy_concept_id, extraction_method, verification_status, evidence_role
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        ev.evidence_id,
                        record.classification_id,
                        ev.judgment_id,
                        ev.document_id,
                        ev.page_number,
                        ev.section,
                        ev.paragraph_offset,
                        ev.char_start,
                        ev.char_end,
                        ev.passage_text,
                        ev.source_hash,
                        ev.annotation_id,
                        ev.metadata_id,
                        ev.taxonomy_concept_id,
                        ev.extraction_method,
                        ev.verification_status,
                        ev.evidence_role,
                    ),
                )

            # Save alternative candidates
            for alt in record.alternative_candidates:
                conn.execute(
                    """
                    INSERT INTO alternative_candidates (
                        classification_id, taxonomy_concept_id, label, score, method
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (record.classification_id, alt.taxonomy_concept_id, alt.label, alt.score, alt.method),
                )

            # Queue for human review if pending
            if record.review_status in ("PENDING_HUMAN_REVIEW", "NEEDS_SOURCE_REVIEW", "NEEDS_TAXONOMY_REVIEW"):
                conn.execute(
                    "INSERT INTO human_reviews (classification_id, assigned_status, queued_at) VALUES (?, ?, ?)",
                    (record.classification_id, record.review_status, utc_now_iso()),
                )

            self._append_audit_log(
                conn,
                entity_type="classification_record",
                entity_id=record.classification_id,
                action="SAVE_VERSION",
                actor_id=actor_id,
                details={
                    "version": record.classification_version,
                    "dimension": record.classification_dimension,
                    "concept_id": record.taxonomy_concept_id,
                    "review_status": record.review_status,
                },
            )
            conn.commit()

    def _append_audit_log(
        self,
        conn: sqlite3.Connection,
        entity_type: str,
        entity_id: str,
        action: str,
        actor_id: str,
        details: Dict[str, Any],
    ) -> None:
        conn.execute(
            """
            INSERT INTO audit_logs (entity_type, entity_id, action, actor_id, details_json, logged_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (entity_type, entity_id, action, actor_id, json.dumps(details, ensure_ascii=False), utc_now_iso()),
        )

    def fetch_classifications(
        self,
        judgment_id: Optional[str] = None,
        review_status: Optional[str] = None,
        dimension: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        query = "SELECT * FROM classification_records WHERE 1=1"
        params: List[Any] = []
        if judgment_id:
            query += " AND judgment_id = ?"
            params.append(judgment_id)
        if review_status:
            query += " AND review_status = ?"
            params.append(review_status)
        if dimension:
            query += " AND classification_dimension = ?"
            params.append(dimension)
        query += " ORDER BY created_at ASC"
        with self.connect() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    def fetch_versions(self, classification_id: str) -> List[Dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM classification_versions WHERE classification_id = ? ORDER BY version_record_id ASC",
                (classification_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def fetch_audit_logs(self, entity_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self.connect() as conn:
            if entity_id:
                rows = conn.execute(
                    "SELECT * FROM audit_logs WHERE entity_id = ? ORDER BY audit_id ASC",
                    (entity_id,),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM audit_logs ORDER BY audit_id ASC").fetchall()
            return [dict(r) for r in rows]
