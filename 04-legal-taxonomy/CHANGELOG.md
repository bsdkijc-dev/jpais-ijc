# Changelog

All notable changes to `04-legal-taxonomy` are documented in this file.

## [1.0.0] - 2026-12-11

### Added
- Repository audit report (`reports/repository-audit.md`) and proposed compatibility layer (`governance/compatibility-layer.md`) for missing upstream modules `00`–`03`.
- Governance framework (`governance/`) covering charter, concept creation, review policy, legal source provenance, temporal versioning, and human approval workflow.
- Five JSON Schemas (`schemas/`) for concepts, concept schemes, relationships, legal references, and legacy mappings.
- Ten independent SKOS-inspired concept schemes (`schemes/`) and nine domain-specific extension modules (`domains/`).
- Source-grounded initial Indonesian legal taxonomy MVP (`data/concepts/`, `data/relationships/`, `data/legal-references/`) and clearly labelled synthetic examples (`data/synthetic-examples/`).
- Non-destructive legacy mapping layer (`mappings/`) with default `--dry-run` import mode.
- Operational SQLite database (`database/taxonomy.sqlite`) with 19 normalized tables, foreign keys, indexes, and audit logging.
- Python taxonomy engine (`src/`), CLI scripts (`scripts/`), and local Streamlit review console (`dashboard/app.py` bound to `127.0.0.1`).
- Offline automated test suite (`tests/`) with 40+ tests covering concept lifecycle, hierarchy, provenance, temporal validity, mappings, exports, and end-to-end validation.
