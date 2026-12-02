# Automated Test Report — `06-legal-knowledge-graph`

**Execution Date:** 2026-12-02  
**Test Command:** `pytest -q`  
**Result:** **46 passed, 0 failed** (0.35s)

## Backend Distinction (Transparency Notice)
- **SQLite Fallback (`SQLiteGraphBackend`):** All 46 tests executed and passed against real in-memory/local SQLite graph storage (`sqlite3 3.40.1`).
- **Live Neo4j Community Edition (`Neo4jGraphBackend`):** **NOT EXECUTED IN SANDBOX** (`neo4j` driver and Neo4j server unavailable in isolated container). Credential-guard security (`NEO4J_PASSWORD` required) verified via unit test.

## Test Coverage Summary
| Test File | Tests | Scope |
| :--- | :---: | :--- |
| `tests/test_nodes.py` | 6 | Node creation, stable IDs, upsert uniqueness, local IDs, PII rejection, metadata connector |
| `tests/test_relationships.py` | 5 | Typed relationships, uniqueness, endpoint checks, `AI_SUGGESTED` != `VERIFIED` |
| `tests/test_provenance.py` | 4 | Provenance audit, SHA-256 preservation, `SourcePassage` linkage, connectors |
| `tests/test_temporal.py` | 4 | Historical validity (2018 vs 2023), `AMENDS`/`REPLACES` chains, interval validation |
| `tests/test_ingestion.py` | 5 | Dry-run mode, idempotent ingestion, rejected records, manifest human-approval gate |
| `tests/test_duplicates.py` | 4 | Duplicate judgments, duplicate relationships, similar-label non-merge safeguard |
| `tests/test_validation.py` | 6 | Orphans, missing properties, allegation/finding distinction, `P4` blocking, quality score |
| `tests/test_queries.py` | 6 | 15 Cypher query library checks, issue/provision/citation/unverified/evidence queries, analytics |
| `tests/test_exports.py` | 6 | JSON, CSV, GraphML, RDF/Turtle, JSON-LD, `P3` export gate, backup/restore, Neo4j env guard |
