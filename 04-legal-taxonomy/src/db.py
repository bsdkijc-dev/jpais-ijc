"""SQLite database schema and reproducible initialization for JPAIS-IJC 04-legal-taxonomy."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Optional

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS concept_schemes (
    scheme_id TEXT PRIMARY KEY,
    dimension_code TEXT NOT NULL,
    preferred_label TEXT NOT NULL,
    english_label TEXT NOT NULL,
    description TEXT NOT NULL,
    language TEXT NOT NULL,
    status TEXT NOT NULL,
    taxonomy_version TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS concepts (
    concept_id TEXT PRIMARY KEY,
    scheme_id TEXT NOT NULL,
    preferred_label_id TEXT NOT NULL,
    preferred_label TEXT NOT NULL,
    english_label TEXT,
    domain TEXT NOT NULL,
    concept_type TEXT NOT NULL,
    language TEXT NOT NULL,
    valid_from TEXT,
    valid_until TEXT,
    taxonomy_version TEXT NOT NULL,
    status TEXT NOT NULL,
    confidence REAL,
    review_status TEXT NOT NULL,
    is_synthetic INTEGER NOT NULL DEFAULT 0,
    synthetic_notice TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (scheme_id) REFERENCES concept_schemes(scheme_id),
    UNIQUE (scheme_id, language, preferred_label)
);

CREATE TABLE IF NOT EXISTS concept_labels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    concept_id TEXT NOT NULL,
    label_type TEXT NOT NULL,
    language TEXT NOT NULL,
    label_text TEXT NOT NULL,
    FOREIGN KEY (concept_id) REFERENCES concepts(concept_id),
    UNIQUE (concept_id, label_type, language, label_text)
);

CREATE TABLE IF NOT EXISTS concept_definitions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    concept_id TEXT NOT NULL,
    language TEXT NOT NULL,
    definition TEXT NOT NULL,
    scope_note TEXT NOT NULL DEFAULT '',
    FOREIGN KEY (concept_id) REFERENCES concepts(concept_id),
    UNIQUE (concept_id, language)
);

CREATE TABLE IF NOT EXISTS concept_relationships (
    relationship_id TEXT PRIMARY KEY,
    source_concept_id TEXT NOT NULL,
    target_concept_id TEXT NOT NULL,
    relationship_type TEXT NOT NULL,
    rationale TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'PROPOSED',
    FOREIGN KEY (source_concept_id) REFERENCES concepts(concept_id),
    FOREIGN KEY (target_concept_id) REFERENCES concepts(concept_id),
    UNIQUE (source_concept_id, target_concept_id, relationship_type)
);

CREATE TABLE IF NOT EXISTS concept_versions (
    version_id INTEGER PRIMARY KEY AUTOINCREMENT,
    concept_id TEXT NOT NULL,
    concept_version TEXT NOT NULL,
    effective_from TEXT,
    effective_until TEXT,
    change_type TEXT NOT NULL,
    previous_version TEXT,
    successor_concept TEXT,
    change_description TEXT NOT NULL,
    source_reference TEXT,
    review_status TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    FOREIGN KEY (concept_id) REFERENCES concepts(concept_id)
);

CREATE TABLE IF NOT EXISTS legal_sources (
    source_id TEXT PRIMARY KEY,
    source_title TEXT NOT NULL,
    issuing_institution TEXT NOT NULL,
    document_identifier TEXT NOT NULL,
    publication_date TEXT,
    relevant_article_or_page TEXT,
    source_url_or_path TEXT,
    retrieval_date TEXT,
    integrity_hash TEXT,
    verification_status TEXT NOT NULL,
    reviewer_decision TEXT NOT NULL,
    legal_status TEXT NOT NULL DEFAULT 'NOT_CHECKED',
    replaced_by TEXT,
    short_title TEXT
);

CREATE TABLE IF NOT EXISTS legal_source_references (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    concept_id TEXT NOT NULL,
    source_id TEXT NOT NULL,
    FOREIGN KEY (concept_id) REFERENCES concepts(concept_id),
    FOREIGN KEY (source_id) REFERENCES legal_sources(source_id),
    UNIQUE (concept_id, source_id)
);

CREATE TABLE IF NOT EXISTS legal_provision_references (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    concept_id TEXT NOT NULL,
    provision_ref TEXT NOT NULL,
    FOREIGN KEY (concept_id) REFERENCES concepts(concept_id),
    UNIQUE (concept_id, provision_ref)
);

CREATE TABLE IF NOT EXISTS concept_provenance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    concept_id TEXT NOT NULL,
    source_id TEXT NOT NULL,
    verification_status TEXT NOT NULL,
    recorded_by TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    FOREIGN KEY (concept_id) REFERENCES concepts(concept_id)
);

CREATE TABLE IF NOT EXISTS taxonomy_mappings (
    legacy_record_id TEXT PRIMARY KEY,
    legacy_label TEXT NOT NULL,
    legacy_source TEXT NOT NULL,
    proposed_concept_id TEXT,
    mapping_type TEXT NOT NULL,
    mapping_rationale TEXT NOT NULL DEFAULT '',
    mapping_confidence REAL NOT NULL DEFAULT 0.0,
    source_reference TEXT,
    review_status TEXT NOT NULL,
    reviewer TEXT,
    review_date TEXT
);

CREATE TABLE IF NOT EXISTS metadata_taxonomy_links (
    link_id INTEGER PRIMARY KEY AUTOINCREMENT,
    metadata_record_id TEXT NOT NULL,
    metadata_field TEXT NOT NULL,
    concept_id TEXT NOT NULL,
    mapping_confidence REAL,
    review_status TEXT NOT NULL DEFAULT 'PENDING_HUMAN_REVIEW',
    FOREIGN KEY (concept_id) REFERENCES concepts(concept_id),
    UNIQUE (metadata_record_id, metadata_field, concept_id)
);

CREATE TABLE IF NOT EXISTS annotation_taxonomy_links (
    link_id INTEGER PRIMARY KEY AUTOINCREMENT,
    annotation_id TEXT NOT NULL,
    annotation_label TEXT NOT NULL,
    concept_id TEXT NOT NULL,
    mapping_type TEXT NOT NULL DEFAULT 'EXACT_MATCH',
    review_status TEXT NOT NULL DEFAULT 'PENDING_HUMAN_REVIEW',
    FOREIGN KEY (concept_id) REFERENCES concepts(concept_id),
    UNIQUE (annotation_id, annotation_label, concept_id)
);

CREATE TABLE IF NOT EXISTS taxonomy_reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    concept_id TEXT NOT NULL,
    reviewer_role TEXT NOT NULL,
    review_date TEXT NOT NULL,
    decision TEXT NOT NULL,
    rationale TEXT NOT NULL,
    source_examined TEXT,
    previous_status TEXT NOT NULL,
    new_status TEXT NOT NULL,
    FOREIGN KEY (concept_id) REFERENCES concepts(concept_id)
);

CREATE TABLE IF NOT EXISTS taxonomy_change_requests (
    request_id INTEGER PRIMARY KEY AUTOINCREMENT,
    concept_id TEXT,
    requested_by TEXT NOT NULL,
    change_type TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'OPEN',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS taxonomy_validation_results (
    validation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_timestamp TEXT NOT NULL,
    severity TEXT NOT NULL,
    validator TEXT NOT NULL,
    code TEXT NOT NULL,
    concept_id TEXT,
    message TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS taxonomy_import_batches (
    batch_id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_path TEXT NOT NULL,
    dry_run INTEGER NOT NULL,
    records_processed INTEGER NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS taxonomy_export_batches (
    batch_id INTEGER PRIMARY KEY AUTOINCREMENT,
    export_format TEXT NOT NULL,
    output_path TEXT NOT NULL,
    records_exported INTEGER NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS taxonomy_audit_logs (
    audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_timestamp TEXT NOT NULL,
    actor TEXT NOT NULL,
    action TEXT NOT NULL,
    target_id TEXT NOT NULL,
    details_json TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_concepts_scheme ON concepts(scheme_id);
CREATE INDEX IF NOT EXISTS idx_concepts_status ON concepts(status);
CREATE INDEX IF NOT EXISTS idx_rel_source ON concept_relationships(source_concept_id);
CREATE INDEX IF NOT EXISTS idx_rel_target ON concept_relationships(target_concept_id);
CREATE INDEX IF NOT EXISTS idx_mappings_type ON taxonomy_mappings(mapping_type);
"""


def get_connection(db_path: Path | str) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Path | str, recreate: bool = False) -> sqlite3.Connection:
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if recreate and db_path.exists():
        db_path.unlink()
    conn = get_connection(db_path)
    conn.executescript(SCHEMA_SQL)
    conn.commit()
    return conn
