-- JPAIS-IJC SQLite Development Fallback Graph Schema
-- Used when Neo4j Community Edition is unavailable (e.g., offline CI or isolated sandbox).

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS nodes (
    node_id TEXT PRIMARY KEY,
    node_type TEXT NOT NULL,
    id_field TEXT NOT NULL,
    data_classification TEXT NOT NULL DEFAULT 'S0',
    properties_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_nodes_type ON nodes(node_type);
CREATE INDEX IF NOT EXISTS idx_nodes_classification ON nodes(data_classification);

CREATE TABLE IF NOT EXISTS relationships (
    relationship_id TEXT PRIMARY KEY,
    relationship_type TEXT NOT NULL,
    source_node_id TEXT NOT NULL,
    target_node_id TEXT NOT NULL,
    source_passage_id TEXT,
    source_document_id TEXT NOT NULL,
    source_hash TEXT NOT NULL,
    assertion_origin TEXT NOT NULL,
    extraction_method TEXT NOT NULL,
    confidence_score REAL NOT NULL,
    verification_status TEXT NOT NULL,
    valid_from TEXT,
    valid_until TEXT,
    reviewer_reference TEXT,
    properties_json TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL,
    FOREIGN KEY (source_node_id) REFERENCES nodes(node_id),
    FOREIGN KEY (target_node_id) REFERENCES nodes(node_id)
);

CREATE INDEX IF NOT EXISTS idx_rels_type ON relationships(relationship_type);
CREATE INDEX IF NOT EXISTS idx_rels_source ON relationships(source_node_id);
CREATE INDEX IF NOT EXISTS idx_rels_target ON relationships(target_node_id);
CREATE INDEX IF NOT EXISTS idx_rels_verification ON relationships(verification_status);

CREATE TABLE IF NOT EXISTS ingestion_batches (
    batch_id TEXT PRIMARY KEY,
    manifest_id TEXT,
    input_hash TEXT NOT NULL,
    dry_run INTEGER NOT NULL DEFAULT 1,
    total_records INTEGER NOT NULL DEFAULT 0,
    accepted_records INTEGER NOT NULL DEFAULT 0,
    rejected_records INTEGER NOT NULL DEFAULT 0,
    errors_json TEXT NOT NULL DEFAULT '[]',
    software_version TEXT NOT NULL,
    processed_at TEXT NOT NULL
);
