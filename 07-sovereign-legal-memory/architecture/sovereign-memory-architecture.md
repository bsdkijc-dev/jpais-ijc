# Sovereign Legal Memory Architecture Specification

**Module:** `07-sovereign-legal-memory`  
**Version:** 1.0.0  
**Target Hardware:** Dell Precision 7540 (Ubuntu Desktop, 64 GB RAM, Quadro T2000 4 GB VRAM, 512 GB SSD) — CPU-capable MVP.

## 1. Beyond Conventional RAG
Conventional RAG chunks unstructured text and ranks by dense vector similarity alone, losing legal authority, temporal validity, judicial role distinctions, and citation provenance. JPAIS-IJC `07-sovereign-legal-memory` implements an 8-layer architecture:

1. **Document Memory** — Cryptographically hashed pointers (`SHA-256`) to approved judgments, statutes, `PERMA`, and `SEMA`.
2. **Metadata Memory** — Structured court, jurisdiction, case number, decision date, legal domain, and procedural stage records.
3. **Annotation Memory** — Channel-separated human-verified propositions, issues, arguments, evidence, findings, reasoning, and outcomes.
4. **Taxonomy Memory** — Controlled legal concept hierarchy with Indonesian/English labels and temporal versions.
5. **Graph Memory** — Validated entity-relationship graph enabling controlled multi-hop traversal.
6. **Temporal Legal Memory** — Effective dates (`valid_from`, `valid_until`), amendment/repeal chains, and transitional rules.
7. **Provenance Memory** — Complete lineage from every retrieved claim back to `source_document_id`, `source_hash`, `page_ref`, and `source_passage_id`.
8. **Audit & Evaluation Memory** — Immutable retrieval logs, quality metrics, and integrity diagnostics.

## 2. Layered Pipeline

```
USER QUERY
   │
   ▼
QUERY UNDERSTANDING ENGINE (Normaliser → Intent Classifier → Parser → Decomposer → Planner)
   │
   ├──► LEXICAL RETRIEVAL (SQLite FTS5 + BM25 + ID Terminology Normalisation)
   ├──► METADATA FILTERING (Court, Case Type, Domain, Date, Source Status)
   ├──► SEMANTIC RETRIEVAL (Local TF-IDF/NumPy fallback; Qdrant/ST adapter)
   ├──► GRAPH RETRIEVAL (Local Graph Store / Neo4j Bolt multi-hop traversal)
   └──► ANNOTATION & TEMPORAL CHANNELS (Status-separated + Effective-date aware)
   │
   ▼
CANDIDATE FUSION (RRF / Weighted Fusion + Authority & Verification Guardrails)
   │
   ▼
LEGAL CONTEXT ENGINE (Source Check + Temporal Validation + Provenance Check + Conflict Detection)
   │
   ▼
EVIDENCE ASSEMBLY (10-part structured context with strict role separation)
   │
   ▼
ANSWER GENERATION INTERFACE & CITATION VALIDATION (Provider-independent; zero external LLM calls)
   │
   ▼
SOURCE-GROUNDED RESPONSE + AUDIT LOGGING
```

## 3. Storage & Technology Roles

| Technology | Role in MVP | Optional Production Scale-Up |
|---|---|---|
| SQLite + FTS5 | Operational memory records, metadata, lexical FTS5 index, local graph tables, audit log | Active in MVP |
| DuckDB | Analytical queries across retrieval evaluation runs & provenance coverage | Active in MVP |
| NumPy TF-IDF | Local zero-dependency semantic vector similarity | SentenceTransformers + Qdrant local |
| Local Graph Store | SQLite/in-memory adjacency graph with validated edge types | Neo4j Community Edition |
| Streamlit | Local research & audit dashboard (`dashboard/app.py`) | Local workstation UI |
