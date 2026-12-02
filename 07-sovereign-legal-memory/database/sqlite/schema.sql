-- SQLite + FTS5 Operational Legal Memory Schema
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS memory_records (
    memory_id TEXT PRIMARY KEY,
    memory_type TEXT NOT NULL,
    source_judgment_id TEXT,
    source_document_id TEXT NOT NULL,
    source_passage_id TEXT,
    taxonomy_concept_id TEXT,
    graph_entity_id TEXT,
    content_reference TEXT NOT NULL,
    summary TEXT NOT NULL,
    language TEXT NOT NULL DEFAULT 'id',
    legal_domain TEXT,
    court_id TEXT,
    case_type TEXT,
    procedural_stage TEXT,
    decision_date TEXT,
    valid_from TEXT,
    valid_until TEXT,
    source_hash TEXT NOT NULL,
    source_status TEXT NOT NULL,
    verification_status TEXT NOT NULL,
    is_synthetic INTEGER NOT NULL DEFAULT 0,
    synthetic_label TEXT,
    memory_version TEXT NOT NULL DEFAULT '1.0.0',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    provenance_json TEXT NOT NULL DEFAULT '[]',
    metadata_json TEXT NOT NULL DEFAULT '{}'
);

CREATE VIRTUAL TABLE IF NOT EXISTS memory_fts USING fts5(
    memory_id UNINDEXED,
    summary,
    legal_domain,
    court_id,
    case_type,
    content_reference,
    tokenize='unicode61'
);

CREATE TABLE IF NOT EXISTS temporal_provisions (
    provision_id TEXT PRIMARY KEY,
    instrument_code TEXT NOT NULL,
    title TEXT NOT NULL,
    valid_from TEXT,
    valid_until TEXT,
    temporal_status TEXT NOT NULL,
    predecessor_id TEXT,
    successor_id TEXT,
    transitional_note TEXT,
    source_document_id TEXT NOT NULL,
    source_hash TEXT NOT NULL,
    verification_status TEXT NOT NULL,
    is_synthetic INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS taxonomy_concepts (
    concept_id TEXT PRIMARY KEY,
    preferred_label_id TEXT NOT NULL,
    preferred_label_en TEXT,
    alt_labels_json TEXT NOT NULL DEFAULT '[]',
    parent_concept_id TEXT,
    definition TEXT NOT NULL,
    scope_note TEXT,
    version TEXT NOT NULL,
    valid_from TEXT,
    valid_until TEXT,
    approval_status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS graph_nodes (
    node_id TEXT PRIMARY KEY,
    node_type TEXT NOT NULL,
    label TEXT NOT NULL,
    memory_id TEXT,
    properties_json TEXT NOT NULL DEFAULT '{}',
    verification_status TEXT NOT NULL,
    is_synthetic INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS graph_edges (
    edge_id TEXT PRIMARY KEY,
    source_node_id TEXT NOT NULL,
    relationship_type TEXT NOT NULL,
    target_node_id TEXT NOT NULL,
    source_passage_id TEXT,
    source_hash TEXT,
    verification_status TEXT NOT NULL,
    is_synthetic INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (source_node_id) REFERENCES graph_nodes(node_id),
    FOREIGN KEY (target_node_id) REFERENCES graph_nodes(node_id)
);

CREATE TABLE IF NOT EXISTS retrieval_audit_log (
    retrieval_id TEXT PRIMARY KEY,
    query_text TEXT NOT NULL,
    normalized_query TEXT NOT NULL,
    intent TEXT NOT NULL,
    channels_used TEXT NOT NULL,
    result_count INTEGER NOT NULL,
    latency_ms REAL NOT NULL,
    verification_summary TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS memory_audit_log (
    audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    memory_id TEXT NOT NULL,
    action TEXT NOT NULL,
    actor TEXT NOT NULL,
    reason TEXT,
    previous_version TEXT,
    new_version TEXT,
    created_at TEXT NOT NULL
);
