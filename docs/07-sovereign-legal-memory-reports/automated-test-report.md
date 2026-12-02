# Automated Test Report — `07-sovereign-legal-memory`

**Date:** 2026-12-02  
**Runner:** `pytest 9.2.0` on Python 3.11.2 (local CPU)  
**Command:** `PYTHONPATH=. pytest -v`  
**Result:** **58 passed, 0 failed** (0.50s)

## Test Suite Breakdown

| Test File | Tests | Scope | Status |
|---|---|---|---|
| `tests/test_query_engine.py` | 6 (`test_01`–`test_06`) | Normalisation, ID/EN parsing, intent, decomposition, ambiguity | PASSED |
| `tests/test_lexical_retrieval.py` | 7 (`test_07`–`test_13`) | FTS5/BM25, exact phrase, metadata filters, status & synthetic isolation | PASSED |
| `tests/test_semantic_retrieval.py` | 5 (`test_14`–`test_18`) | Local TF-IDF/NumPy index, cosine similarity, OOV, Qdrant adapter status | PASSED |
| `tests/test_graph_retrieval.py` | 6 (`test_19`–`test_24`) | 1-hop & multi-hop BFS, path provenance, missing node, Neo4j adapter status | PASSED |
| `tests/test_temporal_retrieval.py` | 6 (`test_25`–`test_30`) | Historical applicability, non-retroactivity, chains, UNCERTAIN marking | PASSED |
| `tests/test_fusion.py` | 5 (`test_31`–`test_35`) | RRF fusion, verified > AI_SUGGESTED guardrail, disputed/rejected handling | PASSED |
| `tests/test_provenance.py` | 5 (`test_36`–`test_40`) | Provenance completeness, cross-module refs, JSON Schema validation | PASSED |
| `tests/test_context_assembly.py` | 5 (`test_41`–`test_45`) | 10-part context, role separation, AI quarantine, conflicts, missing evidence | PASSED |
| `tests/test_citation_validation.py` | 5 (`test_46`–`test_50`) | Grounded citations, broken IDs, hash mismatch, unsupported statements, output gate | PASSED |
| `tests/test_memory_integrity.py` | 8 (`test_51`–`test_58`) | CRUD, duplicates, archival audit, FTS rebuild, IR metrics, security, E2E eval | PASSED |

## Integration Distinction
- **Local SQLite / FTS5 / DuckDB / NumPy TF-IDF / Local Graph**: Executed against live local engines.
- **Neo4j / Qdrant / SentenceTransformers / Streamlit UI**: Not installed in this sandbox; adapter status checks and decoupled backend logic verified, while live external service connections remain `NOT IMPLEMENTED / UNVERIFIED` in this environment.
