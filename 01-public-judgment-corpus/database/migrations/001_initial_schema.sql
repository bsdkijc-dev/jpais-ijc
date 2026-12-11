-- JPAIS-IJC Public Judgment Corpus Database Schema (MVP v1.0.0)
-- Governance Status: PENDING_GOVERNANCE_APPROVAL (GOV-001 not completed)
-- SQLite with strict Foreign Key enforcement and immutable audit_logs

PRAGMA foreign_keys = ON;

-- 1. sources
CREATE TABLE IF NOT EXISTS sources (
    source_id TEXT PRIMARY KEY,
    institution_name TEXT NOT NULL,
    source_name TEXT NOT NULL,
    source_type TEXT NOT NULL CHECK (source_type IN (
        'SUPREME_COURT', 'OFFICIAL_DIRECTORY', 'OFFICIAL_COURT_WEBSITE',
        'JUDICIAL_INSTITUTION_REPO', 'AUTHORISED_PUBLIC_REPO', 'SYNTHETIC_TEST_SOURCE'
    )),
    official_domain TEXT NOT NULL,
    source_url TEXT NOT NULL,
    jurisdiction TEXT NOT NULL,
    available_document_types TEXT NOT NULL,
    access_method TEXT NOT NULL CHECK (access_method IN (
        'MANUAL_REGISTRATION', 'LOCAL_FILE_IMPORT', 'APPROVED_AUTOMATED_COLLECTOR', 'UNASSESSED'
    )),
    access_conditions TEXT NOT NULL,
    collection_permission_status TEXT NOT NULL CHECK (collection_permission_status IN (
        'IDENTIFIED', 'UNDER_ASSESSMENT', 'ACCESS_REVIEW_REQUIRED',
        'APPROVED_FOR_MANUAL_ACCESS', 'APPROVED_FOR_AUTOMATED_ACCESS',
        'RESTRICTED', 'SUSPENDED', 'REJECTED'
    )),
    rate_limit_requirements TEXT NOT NULL DEFAULT 'CONSERVATIVE_PROVISIONAL_DEFAULT',
    terms_review_status TEXT NOT NULL CHECK (terms_review_status IN (
        'NOT_REVIEWED', 'REVIEW_IN_PROGRESS', 'REVIEWED_COMPLIANT',
        'REVIEWED_RESTRICTED', 'PENDING_GOVERNANCE_APPROVAL'
    )),
    last_assessed_at TEXT,
    assessment_evidence TEXT,
    source_reliability_status TEXT NOT NULL CHECK (source_reliability_status IN (
        'UNVERIFIED', 'PROVISIONALLY_VERIFIED', 'VERIFIED_OFFICIAL', 'DISPUTED', 'REJECTED'
    )),
    reviewer_role TEXT NOT NULL DEFAULT 'PENDING_HUMAN_REVIEW',
    is_synthetic INTEGER NOT NULL DEFAULT 0 CHECK (is_synthetic IN (0, 1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- 2. source_assessments
CREATE TABLE IF NOT EXISTS source_assessments (
    assessment_id TEXT PRIMARY KEY,
    source_id TEXT NOT NULL REFERENCES sources(source_id) ON DELETE RESTRICT,
    assessed_by TEXT NOT NULL,
    reviewer_role TEXT NOT NULL,
    assessment_date TEXT NOT NULL,
    robots_txt_checked INTEGER NOT NULL DEFAULT 0 CHECK (robots_txt_checked IN (0, 1)),
    terms_of_use_checked INTEGER NOT NULL DEFAULT 0 CHECK (terms_of_use_checked IN (0, 1)),
    waf_or_captcha_present INTEGER NOT NULL DEFAULT 0 CHECK (waf_or_captcha_present IN (0, 1)),
    recommended_status TEXT NOT NULL CHECK (recommended_status IN (
        'IDENTIFIED', 'UNDER_ASSESSMENT', 'ACCESS_REVIEW_REQUIRED',
        'APPROVED_FOR_MANUAL_ACCESS', 'APPROVED_FOR_AUTOMATED_ACCESS',
        'RESTRICTED', 'SUSPENDED', 'REJECTED'
    )),
    assessment_evidence TEXT NOT NULL,
    governance_status TEXT NOT NULL DEFAULT 'PENDING_GOVERNANCE_APPROVAL',
    created_at TEXT NOT NULL
);

-- 3. collection_permissions
CREATE TABLE IF NOT EXISTS collection_permissions (
    permission_id TEXT PRIMARY KEY,
    source_id TEXT NOT NULL REFERENCES sources(source_id) ON DELETE RESTRICT,
    access_method TEXT NOT NULL CHECK (access_method IN (
        'MANUAL_REGISTRATION', 'LOCAL_FILE_IMPORT', 'APPROVED_AUTOMATED_COLLECTOR'
    )),
    permission_status TEXT NOT NULL CHECK (permission_status IN (
        'PENDING_APPROVAL', 'APPROVED', 'RESTRICTED', 'SUSPENDED', 'REVOKED', 'DENIED'
    )),
    allowed_domain TEXT NOT NULL,
    rate_limit_seconds REAL NOT NULL DEFAULT 5.0 CHECK (rate_limit_seconds >= 1.0),
    max_retries INTEGER NOT NULL DEFAULT 2 CHECK (max_retries >= 0),
    approved_by TEXT,
    approved_at TEXT,
    expires_at TEXT,
    governance_note TEXT NOT NULL DEFAULT 'PENDING_GOVERNANCE_APPROVAL',
    created_at TEXT NOT NULL
);

-- 4. corpus_documents
CREATE TABLE IF NOT EXISTS corpus_documents (
    corpus_document_id TEXT PRIMARY KEY,
    source_document_name TEXT NOT NULL,
    source_id TEXT NOT NULL REFERENCES sources(source_id) ON DELETE RESTRICT,
    source_url TEXT,
    original_filename TEXT NOT NULL,
    local_storage_path TEXT NOT NULL,
    file_size_bytes INTEGER NOT NULL CHECK (file_size_bytes >= 0),
    mime_type TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    imported_at TEXT NOT NULL,
    import_method TEXT NOT NULL CHECK (import_method IN (
        'MANUAL_REGISTRATION', 'LOCAL_FILE_IMPORT', 'APPROVED_AUTOMATED_COLLECTOR'
    )),
    document_integrity_status TEXT NOT NULL DEFAULT 'NOT_CHECKED' CHECK (document_integrity_status IN (
        'NOT_CHECKED', 'VALID', 'INVALID', 'CORRUPTED', 'DUPLICATE', 'QUARANTINED'
    )),
    processing_status TEXT NOT NULL DEFAULT 'REGISTERED' CHECK (processing_status IN (
        'REGISTERED', 'INSPECTED', 'SCREENED', 'QUARANTINED', 'ELIGIBLE_FOR_NEXT_GATE', 'ARCHIVED', 'REJECTED'
    )),
    classification TEXT NOT NULL DEFAULT 'PUBLIC_PROVISIONAL' CHECK (classification IN (
        'S0_SYNTHETIC', 'PUBLIC_PROVISIONAL', 'PUBLIC_VERIFIED', 'RESTRICTED', 'CONFIDENTIAL_QUARANTINE'
    )),
    privacy_review_status TEXT NOT NULL DEFAULT 'NOT_SCREENED' CHECK (privacy_review_status IN (
        'NOT_SCREENED', 'SCREENING_IN_PROGRESS', 'FLAGGED_FOR_REVIEW',
        'HUMAN_REVIEW_REQUIRED', 'REVIEWED_RESTRICTED',
        'REVIEWED_ELIGIBLE_FOR_NEXT_GATE', 'REJECTED_FOR_RELEASE'
    )),
    release_status TEXT NOT NULL DEFAULT 'NOT_APPROVED' CHECK (release_status IN (
        'NOT_APPROVED', 'PENDING_HUMAN_REVIEW', 'ELIGIBLE_FOR_METADATA_EXTRACTION',
        'APPROVED_FOR_RELEASE', 'RESTRICTED_NO_EXPORT', 'REJECTED'
    )),
    court_name TEXT,
    case_number TEXT,
    judgment_date TEXT,
    case_type TEXT,
    current_version_number INTEGER NOT NULL DEFAULT 1 CHECK (current_version_number >= 1),
    is_synthetic INTEGER NOT NULL DEFAULT 0 CHECK (is_synthetic IN (0, 1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- 5. document_versions
CREATE TABLE IF NOT EXISTS document_versions (
    version_id TEXT PRIMARY KEY,
    corpus_document_id TEXT NOT NULL REFERENCES corpus_documents(corpus_document_id) ON DELETE RESTRICT,
    version_number INTEGER NOT NULL CHECK (version_number >= 1),
    previous_version_id TEXT REFERENCES document_versions(version_id),
    sha256 TEXT NOT NULL,
    local_storage_path TEXT NOT NULL,
    storage_tier TEXT NOT NULL CHECK (storage_tier IN (
        'ORIGINAL', 'PROCESSING_COPY', 'OCR_OUTPUT', 'EXTRACTED_TEXT', 'REDACTED_DERIVATIVE', 'APPROVED_RELEASE_COPY'
    )),
    change_reason TEXT NOT NULL,
    created_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE (corpus_document_id, version_number)
);

-- 6. document_hashes
CREATE TABLE IF NOT EXISTS document_hashes (
    hash_id TEXT PRIMARY KEY,
    corpus_document_id TEXT NOT NULL REFERENCES corpus_documents(corpus_document_id) ON DELETE RESTRICT,
    algorithm TEXT NOT NULL DEFAULT 'SHA-256' CHECK (algorithm IN ('SHA-256')),
    digest_hex TEXT NOT NULL,
    computed_at TEXT NOT NULL,
    computed_by TEXT NOT NULL
);

-- 7. duplicate_groups
CREATE TABLE IF NOT EXISTS duplicate_groups (
    duplicate_group_id TEXT PRIMARY KEY,
    detection_level TEXT NOT NULL CHECK (detection_level IN (
        'LEVEL_1_EXACT_SHA256', 'LEVEL_2_METADATA_FILENAME', 'LEVEL_3_CONTENT_SIMILARITY'
    )),
    review_status TEXT NOT NULL DEFAULT 'PENDING_HUMAN_REVIEW' CHECK (review_status IN (
        'PENDING_HUMAN_REVIEW', 'CONFIRMED_EXACT_DUPLICATE', 'CONFIRMED_RELATED_VERSION',
        'CONFIRMED_DISTINCT_DOCUMENTS', 'DEFERRED'
    )),
    created_at TEXT NOT NULL
);

-- 8. duplicate_candidates
CREATE TABLE IF NOT EXISTS duplicate_candidates (
    candidate_id TEXT PRIMARY KEY,
    duplicate_group_id TEXT NOT NULL REFERENCES duplicate_groups(duplicate_group_id) ON DELETE RESTRICT,
    document_id_a TEXT NOT NULL REFERENCES corpus_documents(corpus_document_id) ON DELETE RESTRICT,
    document_id_b TEXT NOT NULL REFERENCES corpus_documents(corpus_document_id) ON DELETE RESTRICT,
    detection_method TEXT NOT NULL,
    similarity_score REAL NOT NULL CHECK (similarity_score >= 0.0 AND similarity_score <= 1.0),
    review_status TEXT NOT NULL DEFAULT 'PENDING_HUMAN_REVIEW' CHECK (review_status IN (
        'PENDING_HUMAN_REVIEW', 'CONFIRMED_DUPLICATE', 'NOT_DUPLICATE', 'RELATED_VERSION'
    )),
    reviewer_decision TEXT,
    decision_evidence TEXT,
    created_at TEXT NOT NULL
);

-- 9. integrity_checks
CREATE TABLE IF NOT EXISTS integrity_checks (
    check_id TEXT PRIMARY KEY,
    corpus_document_id TEXT NOT NULL REFERENCES corpus_documents(corpus_document_id) ON DELETE RESTRICT,
    expected_sha256 TEXT NOT NULL,
    observed_sha256 TEXT NOT NULL,
    integrity_status TEXT NOT NULL CHECK (integrity_status IN (
        'NOT_CHECKED', 'VALID', 'INVALID', 'CORRUPTED', 'DUPLICATE', 'QUARANTINED'
    )),
    checked_at TEXT NOT NULL,
    checked_by TEXT NOT NULL,
    notes TEXT
);

-- 10. pdf_inspections
CREATE TABLE IF NOT EXISTS pdf_inspections (
    inspection_id TEXT PRIMARY KEY,
    corpus_document_id TEXT NOT NULL REFERENCES corpus_documents(corpus_document_id) ON DELETE RESTRICT,
    valid_pdf_signature INTEGER NOT NULL CHECK (valid_pdf_signature IN (0, 1)),
    is_readable INTEGER NOT NULL CHECK (is_readable IN (0, 1)),
    page_count INTEGER NOT NULL CHECK (page_count >= 0),
    file_size_bytes INTEGER NOT NULL CHECK (file_size_bytes >= 0),
    is_encrypted INTEGER NOT NULL CHECK (is_encrypted IN (0, 1)),
    has_extractable_text INTEGER NOT NULL CHECK (has_extractable_text IN (0, 1)),
    blank_page_count INTEGER NOT NULL DEFAULT 0 CHECK (blank_page_count >= 0),
    is_scan_only INTEGER NOT NULL CHECK (is_scan_only IN (0, 1)),
    is_corrupted INTEGER NOT NULL CHECK (is_corrupted IN (0, 1)),
    has_unexpected_embedded_content INTEGER NOT NULL DEFAULT 0 CHECK (has_unexpected_embedded_content IN (0, 1)),
    document_type TEXT NOT NULL CHECK (document_type IN (
        'TEXT_PDF', 'SCANNED_PDF', 'MIXED_PDF', 'IMAGE_ONLY', 'UNKNOWN'
    )),
    inspection_notes TEXT,
    inspected_at TEXT NOT NULL
);

-- 11. privacy_screenings
CREATE TABLE IF NOT EXISTS privacy_screenings (
    screening_id TEXT PRIMARY KEY,
    corpus_document_id TEXT NOT NULL REFERENCES corpus_documents(corpus_document_id) ON DELETE RESTRICT,
    screening_status TEXT NOT NULL CHECK (screening_status IN (
        'NOT_SCREENED', 'SCREENING_IN_PROGRESS', 'FLAGGED_FOR_REVIEW',
        'HUMAN_REVIEW_REQUIRED', 'REVIEWED_RESTRICTED',
        'REVIEWED_ELIGIBLE_FOR_NEXT_GATE', 'REJECTED_FOR_RELEASE'
    )),
    flags_detected INTEGER NOT NULL DEFAULT 0 CHECK (flags_detected >= 0),
    flag_categories TEXT NOT NULL DEFAULT '[]',
    risk_level TEXT NOT NULL CHECK (risk_level IN ('NONE_DETECTED', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    requires_human_review INTEGER NOT NULL DEFAULT 1 CHECK (requires_human_review IN (0, 1)),
    quarantined INTEGER NOT NULL DEFAULT 0 CHECK (quarantined IN (0, 1)),
    screened_at TEXT NOT NULL,
    scanner_version TEXT NOT NULL
);

-- 12. quality_reviews
CREATE TABLE IF NOT EXISTS quality_reviews (
    quality_review_id TEXT PRIMARY KEY,
    corpus_document_id TEXT NOT NULL REFERENCES corpus_documents(corpus_document_id) ON DELETE RESTRICT,
    technical_valid INTEGER NOT NULL CHECK (technical_valid IN (0, 1)),
    metadata_verified INTEGER NOT NULL DEFAULT 0 CHECK (metadata_verified IN (0, 1)),
    provenance_complete INTEGER NOT NULL CHECK (provenance_complete IN (0, 1)),
    quality_score REAL NOT NULL CHECK (quality_score >= 0.0 AND quality_score <= 1.0),
    quality_status TEXT NOT NULL CHECK (quality_status IN (
        'PASS', 'PASS_WITH_LIMITATIONS', 'FAIL', 'NOT_TESTED'
    )),
    review_notes TEXT,
    reviewed_at TEXT NOT NULL
);

-- 13. collection_events
CREATE TABLE IF NOT EXISTS collection_events (
    event_id TEXT PRIMARY KEY,
    source_id TEXT NOT NULL REFERENCES sources(source_id) ON DELETE RESTRICT,
    corpus_document_id TEXT REFERENCES corpus_documents(corpus_document_id) ON DELETE RESTRICT,
    collection_method TEXT NOT NULL CHECK (collection_method IN (
        'MANUAL_REGISTRATION', 'LOCAL_FILE_IMPORT', 'APPROVED_AUTOMATED_COLLECTOR'
    )),
    event_status TEXT NOT NULL CHECK (event_status IN (
        'DRY_RUN', 'COMPLETED', 'BLOCKED_UNAPPROVED', 'BLOCKED_RATE_LIMIT', 'FAILED'
    )),
    operator_id TEXT NOT NULL,
    request_url TEXT,
    http_status INTEGER,
    event_timestamp TEXT NOT NULL,
    notes TEXT
);

-- 14. provenance_records
CREATE TABLE IF NOT EXISTS provenance_records (
    provenance_id TEXT PRIMARY KEY,
    corpus_document_id TEXT NOT NULL REFERENCES corpus_documents(corpus_document_id) ON DELETE RESTRICT,
    source_id TEXT NOT NULL REFERENCES sources(source_id) ON DELETE RESTRICT,
    collection_event_id TEXT REFERENCES collection_events(event_id) ON DELETE RESTRICT,
    source_url TEXT,
    acquired_at TEXT NOT NULL,
    acquired_by TEXT NOT NULL,
    original_sha256 TEXT NOT NULL,
    custody_chain_json TEXT NOT NULL,
    provenance_verified INTEGER NOT NULL DEFAULT 0 CHECK (provenance_verified IN (0, 1)),
    created_at TEXT NOT NULL
);

-- 15. human_review_records
CREATE TABLE IF NOT EXISTS human_review_records (
    review_id TEXT PRIMARY KEY,
    target_type TEXT NOT NULL CHECK (target_type IN ('SOURCE', 'DOCUMENT', 'DUPLICATE', 'PRIVACY', 'RELEASE')),
    target_id TEXT NOT NULL,
    reviewer_id TEXT NOT NULL,
    reviewer_role TEXT NOT NULL,
    decision TEXT NOT NULL CHECK (decision IN (
        'APPROVED', 'APPROVED_WITH_CONDITIONS', 'RESTRICTED', 'REJECTED', 'DEFERRED', 'PENDING_GOVERNANCE_APPROVAL'
    )),
    decision_rationale TEXT NOT NULL,
    evidence_ref TEXT,
    reviewed_at TEXT NOT NULL
);

-- 16. release_records
CREATE TABLE IF NOT EXISTS release_records (
    release_id TEXT PRIMARY KEY,
    corpus_document_id TEXT NOT NULL REFERENCES corpus_documents(corpus_document_id) ON DELETE RESTRICT,
    export_id TEXT,
    release_status TEXT NOT NULL CHECK (release_status IN (
        'NOT_APPROVED', 'PENDING_HUMAN_REVIEW', 'ELIGIBLE_FOR_METADATA_EXTRACTION',
        'APPROVED_FOR_RELEASE', 'RESTRICTED_NO_EXPORT', 'REJECTED'
    )),
    classification TEXT NOT NULL CHECK (classification IN (
        'S0_SYNTHETIC', 'PUBLIC_PROVISIONAL', 'PUBLIC_VERIFIED', 'RESTRICTED', 'CONFIDENTIAL_QUARANTINE'
    )),
    human_review_id TEXT REFERENCES human_review_records(review_id) ON DELETE RESTRICT,
    governance_approval_status TEXT NOT NULL DEFAULT 'PENDING_GOVERNANCE_APPROVAL',
    released_at TEXT,
    notes TEXT
);

-- 17. audit_logs (append-only / immutable)
CREATE TABLE IF NOT EXISTS audit_logs (
    audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_timestamp TEXT NOT NULL,
    actor_id TEXT NOT NULL,
    action TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    previous_state TEXT,
    new_state TEXT,
    details TEXT NOT NULL
);

CREATE TRIGGER IF NOT EXISTS prevent_audit_log_update
BEFORE UPDATE ON audit_logs
BEGIN
    SELECT RAISE(ABORT, 'audit_logs is immutable and cannot be updated');
END;

CREATE TRIGGER IF NOT EXISTS prevent_audit_log_delete
BEFORE DELETE ON audit_logs
BEGIN
    SELECT RAISE(ABORT, 'audit_logs is immutable and cannot be deleted');
END;
