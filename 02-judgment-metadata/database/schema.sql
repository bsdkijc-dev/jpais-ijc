-- JPAIS-IJC Judgment Metadata Registry SQLite Schema (v1.0.0)
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS court_dictionary (
    court_code TEXT PRIMARY KEY,
    canonical_name TEXT NOT NULL UNIQUE,
    court_level TEXT NOT NULL,
    jurisdiction TEXT NOT NULL,
    location TEXT,
    aliases_pipe TEXT,
    is_historical INTEGER NOT NULL DEFAULT 0 CHECK (is_historical IN (0, 1)),
    active_from TEXT,
    active_to TEXT
);

CREATE TABLE IF NOT EXISTS case_type_dictionary (
    case_type_code TEXT PRIMARY KEY,
    canonical_name TEXT NOT NULL,
    case_category TEXT NOT NULL,
    jurisdiction TEXT NOT NULL,
    aliases_pipe TEXT
);

CREATE TABLE IF NOT EXISTS source_references (
    source_document_id TEXT PRIMARY KEY,
    source_identifier TEXT NOT NULL UNIQUE,
    source_name TEXT NOT NULL,
    source_url TEXT,
    source_hash TEXT,
    retrieval_timestamp TEXT NOT NULL,
    file_format TEXT,
    is_immutable INTEGER NOT NULL DEFAULT 1 CHECK (is_immutable IN (0, 1))
);

CREATE TABLE IF NOT EXISTS judgment_metadata (
    metadata_id TEXT PRIMARY KEY,
    judgment_id TEXT NOT NULL UNIQUE,
    source_identifier TEXT NOT NULL,
    source_document_id TEXT NOT NULL,
    canonical_record_id TEXT NOT NULL UNIQUE,
    metadata_schema_version TEXT NOT NULL,
    court_name_original TEXT,
    court_name_normalised TEXT,
    court_level TEXT DEFAULT 'UNMAPPED',
    jurisdiction TEXT DEFAULT 'UNMAPPED',
    case_number_original TEXT,
    case_number_normalised TEXT,
    case_type_original TEXT,
    case_type_normalised TEXT DEFAULT 'UNMAPPED',
    case_category TEXT,
    judgment_date TEXT,
    judgment_date_original TEXT,
    decision_type TEXT,
    disposition TEXT,
    decision_status TEXT,
    document_title TEXT,
    page_count INTEGER,
    source_document_hash TEXT,
    extraction_status TEXT,
    ocr_status TEXT,
    field_completeness REAL NOT NULL DEFAULT 0.0,
    extraction_confidence REAL NOT NULL DEFAULT 0.0,
    validation_status TEXT NOT NULL DEFAULT 'PENDING' CHECK (validation_status IN ('PENDING', 'VALID', 'VALID_WITH_WARNINGS', 'INVALID')),
    human_review_status TEXT NOT NULL DEFAULT 'EXTRACTED' CHECK (
        human_review_status IN (
            'EXTRACTED', 'SCHEMA_VALIDATED', 'QUALITY_CHECKED', 'PENDING_HUMAN_REVIEW',
            'VERIFIED', 'APPROVED_FOR_DOWNSTREAM_USE', 'NEEDS_CORRECTION',
            'INCOMPLETE', 'DISPUTED', 'REJECTED', 'WITHDRAWN'
        )
    ),
    reviewer_role TEXT,
    review_timestamp TEXT,
    data_classification TEXT NOT NULL DEFAULT 'INTERNAL' CHECK (data_classification IN ('PUBLIC', 'INTERNAL', 'RESTRICTED', 'SYNTHETIC_DEMO')),
    privacy_review_status TEXT NOT NULL DEFAULT 'PENDING_PRIVACY_REVIEW',
    publication_eligibility TEXT NOT NULL DEFAULT 'INTERNAL_ONLY' CHECK (publication_eligibility IN ('ELIGIBLE_PUBLIC', 'INTERNAL_ONLY', 'RESTRICTED_DO_NOT_PUBLISH', 'SYNTHETIC_ONLY')),
    release_approval_reference TEXT,
    raw_record_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (source_document_id) REFERENCES source_references(source_document_id)
);

CREATE TABLE IF NOT EXISTS metadata_fields (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    metadata_id TEXT NOT NULL,
    field_name TEXT NOT NULL,
    machine_value TEXT,
    verified_value TEXT,
    is_unavailable INTEGER NOT NULL DEFAULT 0 CHECK (is_unavailable IN (0, 1)),
    verification_status TEXT NOT NULL DEFAULT 'UNVERIFIED_MACHINE',
    updated_at TEXT NOT NULL,
    UNIQUE (metadata_id, field_name),
    FOREIGN KEY (metadata_id) REFERENCES judgment_metadata(metadata_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS field_provenance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    metadata_id TEXT NOT NULL,
    field_name TEXT NOT NULL,
    source_document_id TEXT NOT NULL,
    page_number INTEGER,
    section TEXT,
    sheet_name TEXT,
    row_number INTEGER,
    extraction_method TEXT NOT NULL,
    confidence REAL NOT NULL,
    confidence_reason TEXT,
    verification_status TEXT NOT NULL,
    FOREIGN KEY (metadata_id) REFERENCES judgment_metadata(metadata_id) ON DELETE CASCADE,
    FOREIGN KEY (source_document_id) REFERENCES source_references(source_document_id)
);

CREATE TABLE IF NOT EXISTS legal_reference_candidates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    metadata_id TEXT NOT NULL,
    ref_type TEXT NOT NULL CHECK (ref_type IN ('LEGISLATION', 'LEGAL_ISSUE', 'PRECEDENT', 'CITED_DECISION')),
    reference_value TEXT NOT NULL,
    page_number INTEGER,
    confidence REAL NOT NULL,
    is_verified INTEGER NOT NULL DEFAULT 0 CHECK (is_verified IN (0, 1)),
    FOREIGN KEY (metadata_id) REFERENCES judgment_metadata(metadata_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS extraction_events (
    event_id TEXT PRIMARY KEY,
    source_document_id TEXT NOT NULL,
    extraction_tool TEXT NOT NULL,
    extraction_version TEXT NOT NULL,
    extraction_status TEXT NOT NULL,
    ocr_status TEXT,
    error_message TEXT,
    executed_at TEXT NOT NULL,
    FOREIGN KEY (source_document_id) REFERENCES source_references(source_document_id)
);

CREATE TABLE IF NOT EXISTS metadata_versions (
    version_id INTEGER PRIMARY KEY AUTOINCREMENT,
    metadata_id TEXT NOT NULL,
    version_number INTEGER NOT NULL,
    snapshot_json TEXT NOT NULL,
    change_reason TEXT NOT NULL,
    changed_by TEXT NOT NULL,
    changed_at TEXT NOT NULL,
    UNIQUE (metadata_id, version_number),
    FOREIGN KEY (metadata_id) REFERENCES judgment_metadata(metadata_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS metadata_reviews (
    review_id TEXT PRIMARY KEY,
    metadata_id TEXT NOT NULL,
    reviewer_id TEXT,
    reviewer_role TEXT NOT NULL,
    previous_status TEXT NOT NULL,
    new_status TEXT NOT NULL,
    review_notes TEXT,
    field_actions_json TEXT NOT NULL,
    reviewed_at TEXT NOT NULL,
    FOREIGN KEY (metadata_id) REFERENCES judgment_metadata(metadata_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS duplicate_candidates (
    candidate_id INTEGER PRIMARY KEY AUTOINCREMENT,
    record_a_id TEXT NOT NULL,
    record_b_id TEXT NOT NULL,
    match_type TEXT NOT NULL,
    confidence REAL NOT NULL,
    is_ambiguous INTEGER NOT NULL CHECK (is_ambiguous IN (0, 1)),
    evidence TEXT NOT NULL,
    resolution_status TEXT NOT NULL DEFAULT 'PENDING' CHECK (resolution_status IN ('PENDING', 'MERGED', 'KEPT_SEPARATE', 'NEEDS_FURTHER_INVESTIGATION')),
    decided_by TEXT,
    decision_note TEXT,
    decided_at TEXT,
    UNIQUE (record_a_id, record_b_id, match_type),
    FOREIGN KEY (record_a_id) REFERENCES judgment_metadata(metadata_id) ON DELETE CASCADE,
    FOREIGN KEY (record_b_id) REFERENCES judgment_metadata(metadata_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS import_batches (
    batch_id TEXT PRIMARY KEY,
    source_file TEXT NOT NULL,
    source_hash TEXT NOT NULL,
    sheet_name TEXT NOT NULL,
    mapping_version TEXT NOT NULL,
    total_rows_inspected INTEGER NOT NULL,
    imported_record_count INTEGER NOT NULL,
    rejected_record_count INTEGER NOT NULL,
    imported_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS import_mapping_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_id TEXT NOT NULL,
    source_column TEXT NOT NULL,
    canonical_path TEXT NOT NULL,
    mapping_type TEXT NOT NULL,
    approved INTEGER NOT NULL CHECK (approved IN (0, 1)),
    FOREIGN KEY (batch_id) REFERENCES import_batches(batch_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS validation_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    metadata_id TEXT NOT NULL,
    is_valid INTEGER NOT NULL CHECK (is_valid IN (0, 1)),
    errors_json TEXT NOT NULL,
    warnings_json TEXT NOT NULL,
    validated_at TEXT NOT NULL,
    FOREIGN KEY (metadata_id) REFERENCES judgment_metadata(metadata_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS audit_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    action TEXT NOT NULL,
    actor TEXT NOT NULL,
    details TEXT,
    created_at TEXT NOT NULL
);
