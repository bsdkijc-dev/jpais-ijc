-- JPAIS-IJC Micro-Agent 011 SQLite Control Plane Schema
-- Enforce foreign keys on every connection: PRAGMA foreign_keys = ON;

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS generation_runs (
    run_id TEXT PRIMARY KEY,
    generator_version TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    profile_name TEXT NOT NULL,
    random_seed INTEGER NOT NULL,
    config_json TEXT NOT NULL,
    started_at_utc TEXT NOT NULL,
    completed_at_utc TEXT,
    record_count INTEGER NOT NULL DEFAULT 0,
    validation_status TEXT NOT NULL DEFAULT 'PENDING',
    lifecycle_state TEXT NOT NULL DEFAULT 'GENERATED'
);

CREATE TABLE IF NOT EXISTS dataset_manifests (
    manifest_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    classification TEXT NOT NULL CHECK (classification IN ('S0_SYNTHETIC', 'S0_NEGATIVE_FIXTURE')),
    lifecycle_state TEXT NOT NULL CHECK (lifecycle_state IN (
        'GENERATED', 'SCHEMA_VALIDATED', 'QUALITY_VALIDATED',
        'PROVENANCE_VALIDATED', 'PRIVACY_REVIEWED', 'HUMAN_REVIEWED',
        'APPROVED_FOR_RELEASE', 'PUBLISHED'
    )),
    manifest_json TEXT NOT NULL,
    created_at_utc TEXT NOT NULL,
    updated_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS synthetic_documents (
    judgment_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    case_id TEXT NOT NULL UNIQUE,
    court_id TEXT NOT NULL,
    classification TEXT NOT NULL CHECK (classification = 'S0_SYNTHETIC'),
    economic_justice_track TEXT NOT NULL,
    complexity_level INTEGER NOT NULL CHECK (complexity_level BETWEEN 1 AND 5),
    decision_date TEXT NOT NULL,
    watermark_present INTEGER NOT NULL CHECK (watermark_present = 1),
    payload_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS synthetic_metadata (
    meta_id TEXT PRIMARY KEY,
    judgment_id TEXT NOT NULL REFERENCES synthetic_documents(judgment_id) ON DELETE CASCADE,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    classification TEXT NOT NULL CHECK (classification = 'S0_SYNTHETIC'),
    noise_profile TEXT NOT NULL,
    payload_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS synthetic_annotations (
    annotation_id TEXT PRIMARY KEY,
    judgment_id TEXT NOT NULL REFERENCES synthetic_documents(judgment_id) ON DELETE CASCADE,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    classification TEXT NOT NULL CHECK (classification = 'S0_SYNTHETIC'),
    epistemic_label TEXT NOT NULL CHECK (epistemic_label IN (
        'PARTY_ALLEGATION', 'DISPUTED_FACT', 'EVIDENCE_ITEM',
        'JUDICIAL_REASONING', 'JUDICIAL_FINDING', 'AI_SUGGESTION'
    )),
    payload_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS synthetic_taxonomy (
    concept_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    classification TEXT NOT NULL CHECK (classification = 'S0_SYNTHETIC'),
    concept_tag TEXT NOT NULL CHECK (concept_tag = 'TEST_ONLY_CONCEPT'),
    preferred_label TEXT NOT NULL,
    broader_concept TEXT,
    payload_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS synthetic_classifications (
    cls_id TEXT PRIMARY KEY,
    judgment_id TEXT NOT NULL REFERENCES synthetic_documents(judgment_id) ON DELETE CASCADE,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    classification TEXT NOT NULL CHECK (classification = 'S0_SYNTHETIC'),
    split_name TEXT NOT NULL CHECK (split_name IN ('train', 'val', 'test')),
    primary_label TEXT NOT NULL,
    payload_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS synthetic_graph_nodes (
    node_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    classification TEXT NOT NULL CHECK (classification = 'S0_SYNTHETIC'),
    node_type TEXT NOT NULL CHECK (node_type IN (
        'Judgment', 'Court', 'LegalDomain', 'LegalIssue', 'LegalProvision',
        'PartyRole', 'FactualProposition', 'EvidenceItem', 'JudicialFinding', 'Remedy'
    )),
    payload_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS synthetic_graph_relationships (
    edge_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    source_node_id TEXT NOT NULL REFERENCES synthetic_graph_nodes(node_id) ON DELETE CASCADE,
    target_node_id TEXT NOT NULL REFERENCES synthetic_graph_nodes(node_id) ON DELETE CASCADE,
    relationship_type TEXT NOT NULL CHECK (relationship_type IN (
        'DECIDED_BY', 'ADDRESSES_ISSUE', 'CITES_PROVISION', 'REACHES_FINDING', 'GROUNDED_IN'
    )),
    classification TEXT NOT NULL CHECK (classification = 'S0_SYNTHETIC'),
    payload_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS synthetic_memory_records (
    memory_id TEXT PRIMARY KEY,
    judgment_id TEXT NOT NULL REFERENCES synthetic_documents(judgment_id) ON DELETE CASCADE,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    classification TEXT NOT NULL CHECK (classification = 'S0_SYNTHETIC'),
    query_type TEXT NOT NULL,
    payload_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS synthetic_queries (
    query_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    classification TEXT NOT NULL CHECK (classification = 'S0_SYNTHETIC'),
    query_text TEXT NOT NULL,
    payload_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS synthetic_relevance_labels (
    rel_id TEXT PRIMARY KEY,
    query_id TEXT NOT NULL REFERENCES synthetic_queries(query_id) ON DELETE CASCADE,
    judgment_id TEXT NOT NULL REFERENCES synthetic_documents(judgment_id) ON DELETE CASCADE,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    relevance_grade INTEGER NOT NULL CHECK (relevance_grade BETWEEN 0 AND 3),
    classification TEXT NOT NULL CHECK (classification = 'S0_SYNTHETIC')
);

CREATE TABLE IF NOT EXISTS synthetic_answer_claims (
    claim_id TEXT PRIMARY KEY,
    judgment_id TEXT NOT NULL REFERENCES synthetic_documents(judgment_id) ON DELETE CASCADE,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    classification TEXT NOT NULL CHECK (classification = 'S0_SYNTHETIC'),
    grounding_label TEXT NOT NULL CHECK (grounding_label IN (
        'EXACT_CITATION', 'MISSING_CITATION', 'MISLEADING_CITATION',
        'ALLEGATION_FINDING_CONFLATION', 'OUTDATED_SYNTHETIC_RULE', 'MANDATORY_ABSTENTION'
    )),
    payload_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS synthetic_provenance (
    provenance_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    seed_used INTEGER NOT NULL,
    created_at_utc TEXT NOT NULL,
    sha256_digest TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS synthetic_edge_cases (
    fixture_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    scenario_code TEXT NOT NULL,
    classification TEXT NOT NULL CHECK (classification = 'S0_NEGATIVE_FIXTURE'),
    expected_validator_result TEXT NOT NULL,
    payload_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dataset_validation_runs (
    validation_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    validation_mode TEXT NOT NULL CHECK (validation_mode IN ('STRICT', 'EXPERIMENT')),
    passed INTEGER NOT NULL CHECK (passed IN (0, 1)),
    error_count INTEGER NOT NULL DEFAULT 0,
    executed_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dataset_validation_errors (
    error_id TEXT PRIMARY KEY,
    validation_id TEXT NOT NULL REFERENCES dataset_validation_runs(validation_id) ON DELETE CASCADE,
    entity_id TEXT NOT NULL,
    error_code TEXT NOT NULL,
    error_message TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dataset_hashes (
    hash_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    file_path TEXT NOT NULL,
    sha256_hex TEXT NOT NULL,
    byte_size INTEGER NOT NULL,
    record_count INTEGER NOT NULL,
    computed_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dataset_exports (
    export_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    export_format TEXT NOT NULL,
    output_path TEXT NOT NULL,
    target_platform TEXT NOT NULL DEFAULT 'LOCAL_PRIVATE',
    exported_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dataset_release_reviews (
    review_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    reviewer TEXT NOT NULL,
    checklist_passed INTEGER NOT NULL CHECK (checklist_passed IN (0, 1)),
    notes TEXT,
    reviewed_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS human_approvals (
    approval_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES generation_runs(run_id) ON DELETE CASCADE,
    approver TEXT NOT NULL,
    decision TEXT NOT NULL CHECK (decision IN ('PENDING', 'APPROVED', 'REJECTED')),
    target_destination TEXT NOT NULL CHECK (target_destination IN ('LOCAL_ONLY', 'GITHUB_BSDKIJC_DEV', 'KAGGLE_JUDICIALCOLLEGE')),
    decided_at_utc TEXT NOT NULL,
    rationale TEXT
);

CREATE TABLE IF NOT EXISTS audit_logs (
    log_id TEXT PRIMARY KEY,
    run_id TEXT REFERENCES generation_runs(run_id) ON DELETE SET NULL,
    actor TEXT NOT NULL,
    action TEXT NOT NULL,
    details_json TEXT NOT NULL,
    logged_at_utc TEXT NOT NULL
);
