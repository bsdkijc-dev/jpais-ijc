# Memory Data Dictionary

**Module:** `07-sovereign-legal-memory`  
**Version:** 1.0.0

## 1. Core Memory Record (`memory-record.schema.json`)

| Field | Type | Required | Description |
|---|---|---|---|
| `memory_id` | string | Yes | Stable unique ID (e.g., `JPAIS-MEM-000001`) |
| `memory_type` | enum | Yes | `JUDGMENT`, `LEGAL_PROVISION`, `LEGAL_ISSUE`, `PARTY_ARGUMENT`, `EVIDENCE_ITEM`, `JUDICIAL_FINDING`, `JUDICIAL_REASONING`, `OUTCOME`, `TAXONOMY_CONCEPT`, `SOURCE_PASSAGE` |
| `source_judgment_id` | string | No | Reference to Judgment ID in Agent 003 |
| `source_document_id` | string | Yes | Reference to Document ID in Agent 002 |
| `source_passage_id` | string | No | Reference to Passage ID in Agent 004 |
| `taxonomy_concept_id` | string | No | Reference to Concept ID in Agent 005 |
| `graph_entity_id` | string | No | Reference to Node ID in Agent 007 |
| `content_reference` | string | Yes | Pointer/URI/section reference (never a full PDF blob) |
| `summary` | string | Yes | Concise structured text indexed for retrieval |
| `language` | string | Yes | ISO-639-1 (`id`, `en`) |
| `legal_domain` | string | No | e.g., `PERDATA`, `PIDANA`, `TUN`, `KONSTITUSI`, `NIAGA`, `KETENAGAKERJAAN`, `LINGKUNGAN` |
| `court_id` | string | No | Court identifier from Agent 003 |
| `case_type` | string | No | Case type from Agent 003 |
| `decision_date` | string | No | ISO-8601 date (`YYYY-MM-DD`) |
| `valid_from` | string/null | No | Effective start date (`YYYY-MM-DD`) |
| `valid_until` | string/null | No | Effective end date (`YYYY-MM-DD` or `null` if in force) |
| `source_hash` | string | Yes | SHA-256 hex digest of source passage/document |
| `source_status` | enum | Yes | `APPROVED_PUBLIC`, `RESTRICTED_INTERNAL`, `SYNTHETIC_DEMO`, `DEPRECATED` |
| `verification_status` | enum | Yes | `VERIFIED`, `VERIFIED_WITH_CORRECTIONS`, `PENDING_HUMAN_REVIEW`, `AI_SUGGESTED`, `DISPUTED`, `REJECTED` |
| `is_synthetic` | boolean | Yes | `true` for synthetic demonstration records |
| `memory_version` | string | Yes | Semantic version (`1.0.0`) |
| `created_at` | string | Yes | ISO-8601 UTC timestamp |
| `updated_at` | string | Yes | ISO-8601 UTC timestamp |
| `provenance` | array | Yes | List of provenance objects (`provenance.schema.json`) |
