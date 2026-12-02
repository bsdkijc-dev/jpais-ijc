# Recommended Specification — JPAIS-IJC Micro-Agent 007 (`06-legal-knowledge-graph`)

**Target Directory:** `06-legal-knowledge-graph/`  
**Role:** Judicial Legal Knowledge Graph Construction & Provenance Graph Agent  

## 1. Mission
Consume verified judgment metadata (`02`), verified annotations (`03`), approved taxonomy concepts (`04`), and human-reviewed case classifications (`05`) to build a local-first, provenance-preserving legal knowledge graph (Neo4j / SQLite / RDF-JSON-LD on `127.0.0.1`).

## 2. Primary Inputs from `05-case-classification`
- `DownstreamExporter.export_knowledge_graph_triples(verified_only=True)`
- Typed triples: `(Judgment)-[HAS_LEGAL_DOMAIN|HAS_CASE_TYPE|HAS_LEGAL_ISSUE|HAS_LEGAL_PRINCIPLE|HAS_PROCEDURAL_STAGE|HAS_EVIDENCE_TYPE|HAS_JUDICIAL_REASONING|HAS_OUTCOME_REMEDY]->(TaxonomyConcept)`
- Required edge properties: `classification_id`, `review_status`, `confidence_type`, `source_references`, `is_synthetic`.

## 3. Mandatory Safeguards
- Never ingest `PENDING_HUMAN_REVIEW` or `REJECTED` classifications as verified graph facts; tag any non-verified candidate edges explicitly as `CANDIDATE_EDGE`.
- Strictly isolate `is_synthetic=True` subgraphs from official public judgment graphs.
- Preserve bidirectional provenance links to source passages and statutory provisions.
