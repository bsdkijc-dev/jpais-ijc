# Changelog

All notable changes to `jpais-ijc/08-ai-evaluation` are documented in this file.

## [0.1.0] - 2026-12-02
### Added
- Phase 1: Repository audit, integration assessment, and dependency/risk register (`reports/baseline/repository_audit_and_integration_assessment.md`).
- Phase 2: Governance policies (`governance/*.md`), JSON Schemas (`schemas/*.schema.json`), and YAML configurations (`config/*.yaml`).
- Phase 3: SQLite schema (`database/schema.sql`, 26 tables), migration runner, repository layer, provenance & reproducibility engine.
- Phase 4: Pure-Python/NumPy/SciPy metric library (classification, retrieval, inter-annotator agreement, extraction, graph integrity, answer grounding).
- Phase 5: Synthetic benchmark generator covering 40+ judicial AI failure, safety, privacy, and reliability scenarios (`datasets/synthetic/`).
- Phase 6: 10 modular evaluators (Corpus, Metadata, Annotation, Taxonomy, Classification, Knowledge Graph, Retrieval, Answer Grounding, Privacy & Safety, Performance) and adapter layer for Agents 001–010.
- Phase 7: Automated Markdown/JSON reporting suite (18 reports), integrated scorecard, and optional Streamlit dashboard (`dashboard/app.py`).
- Phase 8: Automated unit, integration, security, and regression test suite (70+ tests).
