-- DuckDB Analytical & Evaluation Queries for JPAIS-IJC 07-sovereign-legal-memory
CREATE TABLE IF NOT EXISTS eval_runs (
    run_id VARCHAR PRIMARY KEY,
    channel VARCHAR,
    precision_at_5 DOUBLE,
    recall_at_5 DOUBLE,
    mrr DOUBLE,
    map_score DOUBLE,
    ndcg_at_5 DOUBLE,
    avg_latency_ms DOUBLE,
    provenance_completeness DOUBLE,
    temporal_correctness DOUBLE,
    citation_validity DOUBLE,
    created_at VARCHAR
);
