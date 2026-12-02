# Integration Map (Agents 001–010)

| Upstream Module | Adapter Class (`src/integrations/`) | Live Dependency | Sandbox / Fallback Mode |
|---|---|---|---|
| `00-governance-and-standards` | `GovernancePolicyAdapter` | Local Markdown/YAML | Uses `08-ai-evaluation/governance/` |
| `01-public-judgment-corpus` | `CorpusAdapter` | Local PDF/manifest dir | `synthetic_placeholder` |
| `02-judgment-metadata` | `MetadataAdapter` | Local metadata JSONL | `synthetic_placeholder` |
| `03-legal-annotation` | `AnnotationAdapter` | Local annotation JSONL | `synthetic_placeholder` |
| `04-legal-taxonomy` | `TaxonomyAdapter` | Local SKOS/JSON taxonomy | `synthetic_placeholder` |
| `05-case-classification` | `ClassificationAdapter` | Local classifier outputs | `synthetic_placeholder` |
| `06-legal-knowledge-graph` | `KnowledgeGraphAdapter` | Local Neo4j (`127.0.0.1:7687`) | In-memory graph fixture (`NEO4J_NOT_CONNECTED`) |
| `07-sovereign-legal-memory` | `RetrievalAdapter` | Local FTS5 + optional Qdrant | Real local SQLite FTS5 over synthetic corpus (`QDRANT_NOT_CONNECTED`) |
| `09-judicial-transparency` | `TransparencyAdapter` | Sibling `09-judicial-transparency/` | Scorecard & approval status export contract |
