# Changelog

All notable changes to `07-sovereign-legal-memory` will be documented in this file.

## [1.0.0] - 2026-12-02

### Added
- **Phase 1 (Repository Audit)**: Audited `jpais-ijc/` workspace; documented missing upstream modules (`00-governance-and-standards` through `06-legal-knowledge-graph`) and implemented compatibility interfaces in `src/upstream_interfaces.py`.
- **Phase 2 (Architecture & Governance)**: Created 6 governance policies, 6 architecture & data-dictionary specifications, and 6 JSON Schemas (`schemas/`).
- **Phase 3 (Structured Memory MVP)**: Implemented SQLite + FTS5 operational memory store (`src/memory_manager.py`, `src/lexical_retriever.py`) with Indonesian legal terminology normalization, SHA-256 provenance hashing, audit logging, and controlled retention.
- **Phase 4 (Graph Memory Integration)**: Implemented local graph store + Neo4j Bolt compatibility connector (`src/graph_retriever.py`) with multi-hop traversal and path provenance.
- **Phase 5 (Hybrid Retrieval)**: Implemented local TF-IDF/NumPy semantic fallback (`src/semantic_retriever.py`), metadata & annotation channel separation, and authority-guarded RRF/weighted fusion (`src/ranking_engine.py`).
- **Phase 6 (Temporal Retrieval)**: Implemented effective-date filtering, amendment/repeal chain resolution, and uncertain-status flagging (`src/temporal_retriever.py`).
- **Phase 7–8 (Context Assembly & Citation Validation)**: Implemented 10-part structured legal context assembly (`context_engine/`) and source-grounded citation/output validation (`answer_engine/`).
- **Phase 9–11 (Dashboard, Synthetic Dataset, Evaluation & Tests)**: Created synthetic dataset (`datasets/synthetic/`), retrieval evaluation framework (`src/evaluator.py`), Streamlit dashboard (`dashboard/app.py`), CLI scripts (`scripts/`), 50+ automated tests (`tests/`), and final audit reports (`reports/`).
