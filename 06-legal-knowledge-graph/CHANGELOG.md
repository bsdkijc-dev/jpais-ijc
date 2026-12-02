# Changelog

## [1.0.0] - 2026-12-02

### Added
- Phase 1 Repository Audit (`reports/repository-audit.md`) documenting sandbox state and upstream compatibility interfaces.
- Six governance policy documents under `governance/`.
- Controlled legal knowledge graph ontology (`ontology/node-types.yaml`, `ontology/relationship-types.yaml`, `ontology/property-dictionary.yaml`, `ontology/graph-ontology.md`).
- JSON Schemas (`schemas/graph-node-schemas/`, `schemas/graph-relationship-schemas/`, `provenance.schema.json`, `graph-manifest.schema.json`).
- Neo4j Community Edition Cypher suite (`cypher/constraints.cypher`, `cypher/indexes.cypher`, `cypher/ingestion/`, `cypher/validation/`, `cypher/research-queries/`, `cypher/analytics/`).
- Python graph engineering engine (`src/`) with dual `SQLiteGraphBackend` (offline fallback) and `Neo4jGraphBackend` (env-var credentialed).
- Reproducible synthetic MVP dataset (`datasets/synthetic/synthetic_graph_mvp.json` & manifest) explicitly marked `"SYNTHETIC — NOT AN OFFICIAL LEGAL RECORD"`.
- Docker Compose deployment (`docker/Dockerfile`, `docker/docker-compose.yml`) for local Neo4j 5.26.4-community.
- Local Streamlit dashboard (`dashboard/app.py`, `dashboard/pages/`).
- CLI scripts (`scripts/`) defaulting to `--dry-run` for ingestion.
- Comprehensive automated test suite (`tests/`, >= 45 tests) and generated reports (`reports/`).
