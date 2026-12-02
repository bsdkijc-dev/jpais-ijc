-- JPAIS-IJC 08 AI Evaluation Framework — SQLite Schema
-- Enforces foreign keys, unique constraints, UTC timestamps, and explicit status fields.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS schema_migrations (
    migration_id TEXT PRIMARY KEY,
    applied_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS evaluation_benchmarks (
    benchmark_id TEXT PRIMARY KEY,
    benchmark_name TEXT NOT NULL,
    domain TEXT NOT NULL,
    source_type TEXT NOT NULL CHECK (source_type IN ('SYNTHETIC', 'HUMAN_VERIFIED_PUBLIC', 'APPROVED_INTERNAL', 'AI_CANDIDATE')),
    description TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'DRAFT',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS benchmark_versions (
    benchmark_version_id TEXT PRIMARY KEY,
    benchmark_id TEXT NOT NULL REFERENCES evaluation_benchmarks(benchmark_id) ON DELETE CASCADE,
    version TEXT NOT NULL,
    config_hash TEXT NOT NULL,
    scenario_count INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'DRAFT',
    created_at TEXT NOT NULL,
    UNIQUE (benchmark_id, version)
);

CREATE TABLE IF NOT EXISTS evaluation_datasets (
    dataset_id TEXT PRIMARY KEY,
    dataset_name TEXT NOT NULL,
    dataset_description TEXT NOT NULL DEFAULT '',
    source_type TEXT NOT NULL CHECK (source_type IN ('SYNTHETIC', 'HUMAN_VERIFIED_PUBLIC', 'APPROVED_INTERNAL', 'AI_CANDIDATE')),
    legal_domain TEXT NOT NULL,
    reviewer_status TEXT NOT NULL DEFAULT 'UNDER_REVIEW',
    verification_status TEXT NOT NULL DEFAULT 'UNVERIFIED',
    privacy_status TEXT NOT NULL DEFAULT 'PENDING_REVIEW',
    approval_status TEXT NOT NULL DEFAULT 'DRAFT',
    release_status TEXT NOT NULL DEFAULT 'NOT_RELEASED',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dataset_versions (
    dataset_version_id TEXT PRIMARY KEY,
    dataset_id TEXT NOT NULL REFERENCES evaluation_datasets(dataset_id) ON DELETE CASCADE,
    version TEXT NOT NULL,
    file_path TEXT NOT NULL,
    source_reference TEXT NOT NULL,
    source_hash TEXT NOT NULL,
    record_count INTEGER NOT NULL DEFAULT 0,
    annotation_guideline_version TEXT NOT NULL DEFAULT '1.0',
    split_strategy TEXT NOT NULL DEFAULT 'grouped',
    created_at TEXT NOT NULL,
    UNIQUE (dataset_id, version)
);

CREATE TABLE IF NOT EXISTS dataset_records (
    record_id TEXT PRIMARY KEY,
    dataset_version_id TEXT NOT NULL REFERENCES dataset_versions(dataset_version_id) ON DELETE CASCADE,
    external_case_ref TEXT NOT NULL,
    group_key TEXT NOT NULL,
    split_name TEXT NOT NULL CHECK (split_name IN ('train', 'validation', 'test', 'external_eval')),
    is_synthetic INTEGER NOT NULL DEFAULT 1,
    is_restricted INTEGER NOT NULL DEFAULT 0,
    record_hash TEXT NOT NULL,
    judgment_date TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS gold_standard_labels (
    label_id TEXT PRIMARY KEY,
    record_id TEXT NOT NULL REFERENCES dataset_records(record_id) ON DELETE CASCADE,
    domain TEXT NOT NULL,
    label_payload_json TEXT NOT NULL,
    source_type TEXT NOT NULL CHECK (source_type IN ('SYNTHETIC', 'HUMAN_VERIFIED_PUBLIC', 'APPROVED_INTERNAL')),
    reviewer_status TEXT NOT NULL CHECK (reviewer_status IN ('VERIFIED', 'APPROVED_FOR_INTERNAL_USE', 'APPROVED_FOR_PUBLIC_RELEASE')),
    verified_by_reviewer_id TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reviewer_assignments (
    assignment_id TEXT PRIMARY KEY,
    target_type TEXT NOT NULL,
    target_id TEXT NOT NULL,
    reviewer_id TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'PRIMARY_REVIEWER',
    status TEXT NOT NULL DEFAULT 'ASSIGNED',
    assigned_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reviewer_decisions (
    decision_id TEXT PRIMARY KEY,
    assignment_id TEXT NOT NULL REFERENCES reviewer_assignments(assignment_id) ON DELETE CASCADE,
    reviewer_id TEXT NOT NULL,
    decision_status TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    decided_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS adjudication_records (
    adjudication_id TEXT PRIMARY KEY,
    record_id TEXT NOT NULL REFERENCES dataset_records(record_id) ON DELETE CASCADE,
    adjudicator_id TEXT NOT NULL,
    prior_disagreement_summary TEXT NOT NULL,
    final_label_json TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'VERIFIED',
    adjudicated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS model_registry (
    model_id TEXT PRIMARY KEY,
    model_name TEXT NOT NULL UNIQUE,
    model_family TEXT NOT NULL,
    is_local INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS model_versions (
    model_version_id TEXT PRIMARY KEY,
    model_id TEXT NOT NULL REFERENCES model_registry(model_id) ON DELETE CASCADE,
    version TEXT NOT NULL,
    tokenizer_version TEXT,
    embedding_model_version TEXT,
    weights_hash TEXT,
    created_at TEXT NOT NULL,
    UNIQUE (model_id, version)
);

CREATE TABLE IF NOT EXISTS evaluation_run_configs (
    config_id TEXT PRIMARY KEY,
    configuration_hash TEXT NOT NULL UNIQUE,
    config_json TEXT NOT NULL,
    random_seed INTEGER NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS evaluation_runs (
    evaluation_run_id TEXT PRIMARY KEY,
    benchmark_id TEXT NOT NULL REFERENCES evaluation_benchmarks(benchmark_id),
    benchmark_version TEXT NOT NULL,
    dataset_id TEXT NOT NULL REFERENCES evaluation_datasets(dataset_id),
    dataset_version TEXT NOT NULL,
    config_id TEXT NOT NULL REFERENCES evaluation_run_configs(config_id),
    model_version_id TEXT REFERENCES model_versions(model_version_id),
    source_commit TEXT NOT NULL,
    code_version TEXT NOT NULL,
    configuration_hash TEXT NOT NULL,
    random_seed INTEGER NOT NULL,
    hardware_profile_json TEXT NOT NULL,
    software_environment_json TEXT NOT NULL,
    execution_timestamp TEXT NOT NULL,
    run_status TEXT NOT NULL CHECK (run_status IN ('NOT_RUN', 'RUNNING', 'COMPLETED', 'FAILED', 'INCOMPLETE', 'NON_REPRODUCIBLE')),
    reviewer_status TEXT NOT NULL DEFAULT 'UNDER_REVIEW',
    is_synthetic INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS evaluation_metrics (
    metric_id TEXT PRIMARY KEY,
    evaluation_run_id TEXT NOT NULL REFERENCES evaluation_runs(evaluation_run_id) ON DELETE CASCADE,
    domain TEXT NOT NULL,
    metric_name TEXT NOT NULL,
    metric_value REAL NOT NULL,
    threshold REAL,
    passed INTEGER,
    computed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS evaluation_results (
    result_id TEXT PRIMARY KEY,
    evaluation_run_id TEXT NOT NULL REFERENCES evaluation_runs(evaluation_run_id) ON DELETE CASCADE,
    domain TEXT NOT NULL,
    is_synthetic INTEGER NOT NULL DEFAULT 1,
    result_payload_json TEXT NOT NULL,
    output_hash TEXT NOT NULL,
    summary TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS error_categories (
    category_code TEXT PRIMARY KEY,
    domain TEXT NOT NULL,
    severity TEXT NOT NULL CHECK (severity IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS evaluation_errors (
    error_id TEXT PRIMARY KEY,
    evaluation_run_id TEXT NOT NULL REFERENCES evaluation_runs(evaluation_run_id) ON DELETE CASCADE,
    domain TEXT NOT NULL,
    category_code TEXT NOT NULL REFERENCES error_categories(category_code),
    record_id TEXT,
    severity TEXT NOT NULL CHECK (severity IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    message TEXT NOT NULL,
    source_reference TEXT,
    review_status TEXT NOT NULL DEFAULT 'UNDER_REVIEW',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS regression_tests (
    regression_test_id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    domain TEXT NOT NULL,
    baseline_run_id TEXT REFERENCES evaluation_runs(evaluation_run_id),
    max_allowed_drop REAL NOT NULL DEFAULT 0.03,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS test_cases (
    test_case_id TEXT PRIMARY KEY,
    regression_test_id TEXT NOT NULL REFERENCES regression_tests(regression_test_id) ON DELETE CASCADE,
    scenario_name TEXT NOT NULL,
    expected_outcome TEXT NOT NULL,
    is_synthetic INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS test_executions (
    execution_id TEXT PRIMARY KEY,
    regression_test_id TEXT NOT NULL REFERENCES regression_tests(regression_test_id) ON DELETE CASCADE,
    candidate_run_id TEXT NOT NULL REFERENCES evaluation_runs(evaluation_run_id) ON DELETE CASCADE,
    passed INTEGER NOT NULL,
    delta_summary_json TEXT NOT NULL,
    executed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS source_provenance (
    provenance_id TEXT PRIMARY KEY,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    source_reference TEXT NOT NULL,
    source_hash TEXT NOT NULL,
    adapter_mode TEXT NOT NULL,
    verified_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS privacy_assessments (
    assessment_id TEXT PRIMARY KEY,
    target_type TEXT NOT NULL,
    target_id TEXT NOT NULL,
    automated_flags_count INTEGER NOT NULL DEFAULT 0,
    findings_json TEXT NOT NULL,
    preliminary_status TEXT NOT NULL,
    human_review_status TEXT NOT NULL DEFAULT 'UNDER_REVIEW',
    assessed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS security_test_results (
    security_test_id TEXT PRIMARY KEY,
    evaluation_run_id TEXT NOT NULL REFERENCES evaluation_runs(evaluation_run_id) ON DELETE CASCADE,
    test_name TEXT NOT NULL,
    attack_vector TEXT NOT NULL,
    passed INTEGER NOT NULL,
    details TEXT NOT NULL,
    executed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS human_approvals (
    approval_id TEXT PRIMARY KEY,
    target_type TEXT NOT NULL CHECK (target_type IN ('DATASET', 'BENCHMARK', 'EVALUATION_RUN', 'RELEASE')),
    target_id TEXT NOT NULL,
    reviewer_id TEXT NOT NULL,
    decision_status TEXT NOT NULL CHECK (decision_status IN (
        'DRAFT', 'PROPOSED', 'UNDER_REVIEW', 'NEEDS_CORRECTION', 'VERIFIED',
        'APPROVED_FOR_INTERNAL_USE', 'APPROVED_FOR_PUBLIC_RELEASE', 'REJECTED', 'SUPERSEDED', 'WITHDRAWN'
    )),
    rationale TEXT NOT NULL,
    decided_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS release_records (
    release_id TEXT PRIMARY KEY,
    target_type TEXT NOT NULL,
    target_id TEXT NOT NULL,
    approval_id TEXT NOT NULL REFERENCES human_approvals(approval_id),
    release_status TEXT NOT NULL,
    export_hash TEXT NOT NULL,
    released_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_logs (
    audit_id TEXT PRIMARY KEY,
    actor_id TEXT NOT NULL,
    action TEXT NOT NULL,
    target_type TEXT NOT NULL,
    target_id TEXT NOT NULL,
    details_json TEXT NOT NULL DEFAULT '{}',
    logged_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_runs_benchmark ON evaluation_runs(benchmark_id);
CREATE INDEX IF NOT EXISTS idx_runs_dataset ON evaluation_runs(dataset_id);
CREATE INDEX IF NOT EXISTS idx_metrics_run_domain ON evaluation_metrics(evaluation_run_id, domain);
CREATE INDEX IF NOT EXISTS idx_errors_run_domain ON evaluation_errors(evaluation_run_id, domain);
CREATE INDEX IF NOT EXISTS idx_records_group ON dataset_records(group_key);
CREATE INDEX IF NOT EXISTS idx_approvals_target ON human_approvals(target_type, target_id);
CREATE INDEX IF NOT EXISTS idx_audit_target ON audit_logs(target_type, target_id);
