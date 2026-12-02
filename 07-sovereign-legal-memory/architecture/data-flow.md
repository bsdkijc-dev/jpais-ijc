# Data Flow Specification

## 1. Ingestion & Indexing Flow
`Upstream Manifests / Synthetic Dataset` → `UpstreamInterfaceAdapter` → `MemoryManager.ingest_record()` (SHA-256 verification + schema validation) → `SQLite memory_records` + `FTS5 memory_fts` + `LocalGraphStore` + `LocalSemanticIndex`.

## 2. Query & Response Flow
`User Query` → `QueryEngine` → `RetrievalOrchestrator` (Lexical + Metadata + Semantic + Graph + Annotation + Temporal) → `RankingEngine` → `ContextAssembler` → `ProvenanceChecker` + `TemporalChecker` + `ConflictDetector` → `ResponseBuilder` + `CitationValidator` + `OutputValidator` → `AuditLogger` → `Traceable Retrieval Result`.
