# Retrieval Policy

**Module:** `07-sovereign-legal-memory`  
**Status:** Active (v1.0.0)

## 1. Multi-Channel Retrieval Mandate
Legal research queries must not rely solely on dense vector similarity. Retrieval combines:
- **Lexical Retrieval (SQLite FTS5 / BM25)**: Exact terminology, statutory citations (`Pasal`, `UU`, `PP`, `PERMA`), and normalized Indonesian legal terms.
- **Metadata Filtering**: Court, jurisdiction, case type, decision date, legal domain, procedural stage, and source approval status.
- **Semantic Retrieval**: Local TF-IDF/NumPy or local open-weight embedding similarity (Qdrant/SentenceTransformers when available).
- **Graph Retrieval**: Controlled multi-hop traversal over validated ontology relationships.
- **Annotation Retrieval**: Channel-separated retrieval across verification statuses.
- **Temporal Retrieval**: Effective-date filtering and historical legal version resolution.

## 2. Ambiguity & Multiple Interpretations
When a query admits multiple legal interpretations (e.g., overlapping statutory terms or unspecified jurisdiction/period), the Query Understanding Engine must preserve alternative interpretations rather than silently collapsing them.

## 3. Explainability Requirement
Every retrieval result must record:
- Which retrieval channel(s) surfaced the candidate.
- Normalized lexical, semantic, graph, and fusion scores.
- Traversal path (for graph-derived candidates).
- Explicit limitations or missing evidence.
