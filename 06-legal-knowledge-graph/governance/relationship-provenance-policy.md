# Relationship Provenance Policy

## 1. Relationships as First-Class Assertions
In JPAIS-IJC, every legal relationship is a substantive assertion requiring provenance.

## 2. Mandatory Provenance Properties
Every substantive relationship stores:
- `relationship_id`: Stable unique identifier.
- `relationship_type`: Controlled relationship type from `ontology/relationship-types.yaml`.
- `source_passage_id`: Reference to the supporting `SourcePassage` (or documented metadata/instrument reference).
- `source_document_id`: Upstream document identifier.
- `source_hash`: SHA-256 hash of the source document or record.
- `assertion_origin`: One of `HUMAN_CREATED`, `HUMAN_VERIFIED`, `RULE_BASED_EXTRACTED`, `AI_SUGGESTED`, `HUMAN_CORRECTED`, `IMPORTED_FROM_VERIFIED_ANNOTATION`.
- `extraction_method`: Tool, rule set, or human workflow identifier.
- `confidence_score`: Numeric float `[0.0, 1.0]`.
- `verification_status`: `VERIFIED`, `PENDING_HUMAN_REVIEW`, `UNVERIFIED`, `DISPUTED`, `REJECTED`.
- `valid_from` / `valid_until`: ISO-8601 date bounds where temporally scoped.
- `reviewer_reference`: Anonymised reviewer role/ID when human-reviewed.
- `created_at`: ISO-8601 UTC timestamp.

## 3. Design Trade-off Note
Provenance is stored directly on relationship properties in Neo4j/SQLite for fast single-hop Cypher traversal, paired with `SourcePassage` nodes (`GROUNDED_IN` / `SUPPORTS_ANNOTATION`) for full textual traceability.
