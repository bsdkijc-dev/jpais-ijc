# JPAIS-IJC Module 07: Sovereign Legal Memory Intelligence & Knowledge Retrieval

**Version:** 1.0.0  
**Project:** Judicial Policy and AI System — Indonesia Judicial Corpus (`jpais-ijc`)  
**Target Directory:** `07-sovereign-legal-memory/`  
**Deployment:** Local-first, open-source, zero-additional-cost (CPU-capable MVP)

## Overview

`07-sovereign-legal-memory` is a source-grounded, explainable, and human-governed legal memory and retrieval infrastructure for the Indonesia Judicial Corpus. Unlike conventional RAG systems that only retrieve text chunks, it integrates seven distinct memory layers:

1. **Document Memory** — References and integrity hashes to approved public judgments and legal instruments (no duplicate PDF blobs).
2. **Metadata Memory** — Court, jurisdiction, case number, decision date, case type, legal domain, procedural stage, and source status.
3. **Annotation Memory** — Human-verified propositions, issues, arguments, evidence, findings, reasoning, and outcomes separated from AI-suggested items.
4. **Taxonomy Memory** — Controlled legal concepts, preferred/alternative Indonesian & English labels, hierarchy, and temporal versions.
5. **Graph Memory** — Controlled multi-hop traversal over judgments, legal issues, provisions, principles, evidence, and reasoning (local SQLite/in-memory graph + Neo4j connector interface).
6. **Temporal Legal Memory** — Effective dates, amendments, repeals, replacements, and transitional provisions so historical judgments are evaluated under the law in force on their decision date.
7. **Provenance & Audit Memory** — End-to-end traceability (`document_id`, `source_hash`, `page_ref`, `passage_id`, `annotation_id`, `taxonomy_id`, `verification_status`) and immutable retrieval audit logs.

## Quick Start (Local-First MVP)

```bash
cd jpais-ijc/07-sovereign-legal-memory

# 1. Initialise SQLite operational memory & FTS5 indexes with synthetic demo data
python3 scripts/initialise_memory.py

# 2. Validate memory integrity, hashes, provenance, and broken links
python3 scripts/validate_memory.py

# 3. Run an end-to-end Indonesian legal retrieval query
python3 scripts/run_retrieval.py --query "wanprestasi ganti rugi kontrak pengadaan 2018"

# 4. Run retrieval evaluation across all channels
python3 scripts/evaluate_retrieval.py

# 5. Generate audit and quality reports
python3 scripts/generate_reports.py

# 6. Run the automated test suite (50+ tests)
PYTHONPATH=. pytest -v
```

## Implementation Status Summary

| Component | Status | Notes |
|---|---|---|
| Upstream Modules (`00`–`06`) | `GAP_DOCUMENTED` | Not present in workspace; compatibility interfaces provided in `src/upstream_interfaces.py` |
| SQLite + FTS5 Operational & Lexical Store | `IMPLEMENTED & TESTED` | Local CPU-only, zero external dependencies |
| Query Understanding Engine (ID + EN) | `IMPLEMENTED & TESTED` | Normaliser, intent classifier, parser, decomposer, planner |
| Semantic Retrieval (TF-IDF/NumPy + Qdrant/ST adapter) | `IMPLEMENTED & TESTED` | Local TF-IDF/NumPy active; Qdrant/SentenceTransformers adapter ready (`NOT INSTALLED` in sandbox) |
| Graph Retrieval (Local Graph + Neo4j adapter) | `IMPLEMENTED & TESTED` | Local SQLite/in-memory graph active; Neo4j Bolt adapter ready (`NOT INSTALLED` in sandbox) |
| Temporal Legal Retrieval | `IMPLEMENTED & TESTED` | Effective-date filtering, amendment chains, uncertain-status flagging |
| Authority-Guarded Fusion | `IMPLEMENTED & TESTED` | RRF & weighted fusion; verified sources strictly prioritized over AI-suggested |
| Context Assembly & Citation Validation | `IMPLEMENTED & TESTED` | 10-part context, role separation, passage/hash citation checks |
| Retrieval Evaluation Framework | `IMPLEMENTED & TESTED` | P@K, R@K, MRR, MAP, NDCG, latency, provenance & temporal checks |
| Streamlit Research Dashboard | `IMPLEMENTED (UI CODE)` | `streamlit` package not installed in sandbox; backend tested via `pytest` |

## Disclaimer

This infrastructure is a research and decision-support system. It does **not** replace judicial independence, legal professional judgment, or authorised institutional decision-making. All bundled demonstration data is explicitly labeled `SYNTHETIC — NOT AN OFFICIAL LEGAL RECORD`.
