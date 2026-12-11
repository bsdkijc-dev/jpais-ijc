PRAGMA foreign_keys = ON;

-- 1. annotation_projects
CREATE TABLE IF NOT EXISTS annotation_projects (
    project_id TEXT PRIMARY KEY,
    project_name TEXT NOT NULL,
    jurisdiction_domain TEXT NOT NULL,
    schema_version TEXT NOT NULL DEFAULT '1.0',
    classification TEXT NOT NULL DEFAULT 'S0_SYNTHETIC',
    created_at TEXT NOT NULL
);

-- 2. annotation_tasks
CREATE TABLE IF NOT EXISTS annotation_tasks (
    task_id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    judgment_id TEXT NOT NULL,
    document_id TEXT NOT NULL,
    eligibility_status TEXT NOT NULL,
    privacy_screening_status TEXT NOT NULL,
    task_status TEXT NOT NULL DEFAULT 'PENDING',
    created_at TEXT NOT NULL,
    FOREIGN KEY (project_id) REFERENCES annotation_projects(project_id)
);

-- 3. judgment_segments
CREATE TABLE IF NOT EXISTS judgment_segments (
    segment_id TEXT PRIMARY KEY,
    judgment_id TEXT NOT NULL,
    document_id TEXT NOT NULL,
    section_label TEXT NOT NULL,
    section_order INTEGER NOT NULL,
    start_character INTEGER NOT NULL,
    end_character INTEGER NOT NULL,
    segment_text TEXT NOT NULL
);

-- 4. source_passages
CREATE TABLE IF NOT EXISTS source_passages (
    passage_id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL,
    judgment_id TEXT NOT NULL,
    page_number INTEGER,
    section_label TEXT NOT NULL,
    paragraph_identifier TEXT,
    start_character INTEGER NOT NULL,
    end_character INTEGER NOT NULL,
    source_text TEXT NOT NULL,
    source_text_hash TEXT NOT NULL,
    passage_type TEXT NOT NULL,
    extraction_method TEXT NOT NULL,
    ocr_status TEXT NOT NULL DEFAULT 'NATIVE_TEXT',
    ocr_uncertainty_note TEXT,
    coordinate_limitation TEXT,
    verification_status TEXT NOT NULL
);

-- 5. annotations
CREATE TABLE IF NOT EXISTS annotations (
    annotation_id TEXT PRIMARY KEY,
    task_id TEXT,
    judgment_id TEXT NOT NULL,
    schema_version TEXT NOT NULL DEFAULT '1.0',
    annotation_version INTEGER NOT NULL DEFAULT 1,
    jurisdiction_domain TEXT NOT NULL,
    annotation_type TEXT NOT NULL,
    semantic_category TEXT NOT NULL,
    classification TEXT NOT NULL DEFAULT 'S0_SYNTHETIC',
    content_json TEXT NOT NULL,
    origin TEXT NOT NULL,
    confidence REAL NOT NULL CHECK (confidence >= 0.0 AND confidence <= 1.0),
    confidence_level TEXT NOT NULL,
    confidence_basis TEXT NOT NULL,
    review_status TEXT NOT NULL,
    is_analytical_interpretation INTEGER NOT NULL DEFAULT 0,
    original_candidate_json TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (task_id) REFERENCES annotation_tasks(task_id)
);

-- 6. annotation_labels
CREATE TABLE IF NOT EXISTS annotation_labels (
    label_id TEXT PRIMARY KEY,
    annotation_id TEXT NOT NULL,
    label_namespace TEXT NOT NULL,
    label_value TEXT NOT NULL,
    FOREIGN KEY (annotation_id) REFERENCES annotations(annotation_id)
);

-- 7. legal_issues
CREATE TABLE IF NOT EXISTS legal_issues (
    issue_id TEXT PRIMARY KEY,
    annotation_id TEXT NOT NULL,
    judgment_id TEXT NOT NULL,
    issue_category TEXT NOT NULL,
    issue_statement TEXT NOT NULL,
    raised_by TEXT,
    court_addressed INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (annotation_id) REFERENCES annotations(annotation_id)
);

-- 8. fact_annotations
CREATE TABLE IF NOT EXISTS fact_annotations (
    fact_id TEXT PRIMARY KEY,
    annotation_id TEXT NOT NULL,
    judgment_id TEXT NOT NULL,
    fact_category TEXT NOT NULL,
    fact_statement TEXT NOT NULL,
    asserting_party TEXT,
    determined_by_court INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (annotation_id) REFERENCES annotations(annotation_id)
);

-- 9. evidence_annotations
CREATE TABLE IF NOT EXISTS evidence_annotations (
    evidence_id TEXT PRIMARY KEY,
    annotation_id TEXT NOT NULL,
    judgment_id TEXT NOT NULL,
    evidence_type TEXT NOT NULL,
    evidence_description TEXT NOT NULL,
    proposing_party TEXT,
    judicial_treatment TEXT NOT NULL,
    evidentiary_relevance TEXT,
    FOREIGN KEY (annotation_id) REFERENCES annotations(annotation_id)
);

-- 10. reasoning_annotations
CREATE TABLE IF NOT EXISTS reasoning_annotations (
    reasoning_id TEXT PRIMARY KEY,
    annotation_id TEXT NOT NULL,
    judgment_id TEXT NOT NULL,
    reasoning_type TEXT NOT NULL,
    issue_considered TEXT NOT NULL,
    applicable_legal_rule TEXT,
    relevant_facts_json TEXT,
    evidence_considered_json TEXT,
    legal_interpretation TEXT,
    application_of_law TEXT,
    courts_reasoning TEXT NOT NULL,
    intermediate_conclusion TEXT,
    final_conclusion TEXT,
    consideration_category TEXT,
    FOREIGN KEY (annotation_id) REFERENCES annotations(annotation_id)
);

-- 11. legal_reference_annotations
CREATE TABLE IF NOT EXISTS legal_reference_annotations (
    reference_id TEXT PRIMARY KEY,
    annotation_id TEXT NOT NULL,
    judgment_id TEXT NOT NULL,
    legislation_name TEXT NOT NULL,
    article_or_section TEXT,
    paragraph_or_subsection TEXT,
    relevant_legal_rule TEXT,
    court_relied_upon INTEGER NOT NULL DEFAULT 0,
    citation_role TEXT NOT NULL,
    FOREIGN KEY (annotation_id) REFERENCES annotations(annotation_id)
);

-- 12. disposition_annotations
CREATE TABLE IF NOT EXISTS disposition_annotations (
    disposition_id TEXT PRIMARY KEY,
    annotation_id TEXT NOT NULL,
    judgment_id TEXT NOT NULL,
    decision_type TEXT NOT NULL,
    outcome_category TEXT NOT NULL,
    main_disposition TEXT NOT NULL,
    claims_outcome TEXT,
    conviction_or_acquittal TEXT,
    sentence_or_sanction TEXT,
    damages_or_remedies TEXT,
    costs TEXT,
    orders_json TEXT,
    separate_opinions TEXT,
    FOREIGN KEY (annotation_id) REFERENCES annotations(annotation_id)
);

-- 13. annotation_versions
CREATE TABLE IF NOT EXISTS annotation_versions (
    version_id TEXT PRIMARY KEY,
    annotation_id TEXT NOT NULL,
    version_number INTEGER NOT NULL,
    previous_payload_json TEXT,
    new_payload_json TEXT NOT NULL,
    changed_by TEXT NOT NULL,
    change_reason TEXT NOT NULL,
    changed_at TEXT NOT NULL,
    FOREIGN KEY (annotation_id) REFERENCES annotations(annotation_id)
);

-- 14. reviewer_assignments
CREATE TABLE IF NOT EXISTS reviewer_assignments (
    assignment_id TEXT PRIMARY KEY,
    annotation_id TEXT NOT NULL,
    reviewer_id TEXT NOT NULL,
    reviewer_role TEXT NOT NULL,
    assignment_mode TEXT NOT NULL DEFAULT 'AI_VERIFICATION_CHECK',
    assigned_at TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'ASSIGNED',
    FOREIGN KEY (annotation_id) REFERENCES annotations(annotation_id)
);

-- 15. reviewer_decisions
CREATE TABLE IF NOT EXISTS reviewer_decisions (
    review_id TEXT PRIMARY KEY,
    annotation_id TEXT NOT NULL,
    reviewer_id TEXT NOT NULL,
    reviewer_role TEXT NOT NULL,
    decision_action TEXT NOT NULL,
    resulting_status TEXT NOT NULL,
    review_rationale TEXT NOT NULL,
    corrected_content_json TEXT,
    reviewed_at TEXT NOT NULL,
    FOREIGN KEY (annotation_id) REFERENCES annotations(annotation_id)
);

-- 16. discrepancies
CREATE TABLE IF NOT EXISTS discrepancies (
    discrepancy_id TEXT PRIMARY KEY,
    annotation_id TEXT NOT NULL,
    discrepancy_type TEXT NOT NULL,
    reported_by TEXT NOT NULL,
    reviewer_a_label TEXT,
    reviewer_b_label TEXT,
    severity TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'OPEN',
    created_at TEXT NOT NULL,
    FOREIGN KEY (annotation_id) REFERENCES annotations(annotation_id)
);

-- 17. adjudication_records
CREATE TABLE IF NOT EXISTS adjudication_records (
    adjudication_id TEXT PRIMARY KEY,
    discrepancy_id TEXT NOT NULL,
    annotation_id TEXT NOT NULL,
    adjudicator_id TEXT NOT NULL,
    resolved_status TEXT NOT NULL,
    final_semantic_category TEXT NOT NULL,
    adjudication_rationale TEXT NOT NULL,
    adjudicated_at TEXT NOT NULL,
    FOREIGN KEY (discrepancy_id) REFERENCES discrepancies(discrepancy_id),
    FOREIGN KEY (annotation_id) REFERENCES annotations(annotation_id)
);

-- 18. annotation_quality_results
CREATE TABLE IF NOT EXISTS annotation_quality_results (
    quality_run_id TEXT PRIMARY KEY,
    judgment_id TEXT NOT NULL,
    completeness_score REAL NOT NULL,
    source_fidelity_score REAL NOT NULL,
    classification_consistency_score REAL NOT NULL,
    provenance_completeness_score REAL NOT NULL,
    reviewer_agreement_score REAL,
    extraction_reliability_score REAL NOT NULL,
    details_json TEXT NOT NULL,
    evaluated_at TEXT NOT NULL
);

-- 19. provenance_records
CREATE TABLE IF NOT EXISTS provenance_records (
    provenance_id TEXT PRIMARY KEY,
    annotation_id TEXT NOT NULL,
    passage_id TEXT NOT NULL,
    document_id TEXT NOT NULL,
    judgment_id TEXT NOT NULL,
    source_text_hash TEXT NOT NULL,
    extraction_method TEXT NOT NULL,
    verified_integrity INTEGER NOT NULL DEFAULT 0,
    recorded_at TEXT NOT NULL,
    FOREIGN KEY (annotation_id) REFERENCES annotations(annotation_id),
    FOREIGN KEY (passage_id) REFERENCES source_passages(passage_id)
);

-- 20. audit_logs
CREATE TABLE IF NOT EXISTS audit_logs (
    audit_id TEXT PRIMARY KEY,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    action TEXT NOT NULL,
    actor_id TEXT NOT NULL,
    actor_type TEXT NOT NULL,
    details_json TEXT,
    created_at TEXT NOT NULL
);
