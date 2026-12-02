# Changelog — JPAIS-IJC `05-case-classification`

All notable changes to the Judicial Case Classification Intelligence & Decision-Support module are documented in this file.

## [1.0.0] - 2026-12-02

### Added
- **Phase 1 — Repository Audit**: Documented missing upstream modules (`00-governance-and-standards/` through `04-legal-taxonomy/`) and sibling downstream modules (`07-sovereign-legal-memory/`, `08-ai-evaluation/`, `09-judicial-transparency/`). Created documented compatibility interfaces and marked unresolved dependencies.
- **Phase 2 — Classification Architecture & Schemas**: Implemented JSON Schemas (`classification`, `classification-evidence`, `classification-review`, `classification-explanation`, `model-evaluation`), 19-table SQLite operational database with foreign keys, indexes, and immutable audit logs, plus 5 governance policy documents.
- **Phase 3 — Taxonomy Integration**: Implemented `TaxonomyResolver` supporting exact, synonym, hierarchical, controlled vocabulary, and related-concept lookup (without conflating related concepts as equivalent), plus version tracking.
- **Phase 4–6 — Multi-Method Classification Engine**: Implemented rule-based, taxonomy-based, annotation-assisted, text-assisted (Indonesian normalization, TF-IDF, BM25), and optional local ML baseline classifiers across all 8 independent legal classification dimensions with multi-label support.
- **Phase 7 — Human Review Workflow**: Implemented `ReviewManager` and local Streamlit review dashboard (`dashboard/app.py`) enforcing `PENDING_HUMAN_REVIEW` gates and immutable audit history.
- **Phase 8 — Evaluation & Bias Monitoring**: Implemented `EvaluationEngine` (single-label & multi-label metrics, stratified split, duplicate leakage prevention) and `BiasMonitor` (coverage vs. legal pattern distinction).
- **Phase 9–10 — Synthetic Pilot, Tests & Reports**: Created 15-case synthetic Indonesian judgment pilot dataset (`SYNTHETIC — NOT AN OFFICIAL JUDGMENT`), 40+ automated tests, CLI scripts, downstream exporters, and comprehensive implementation/audit reports.
