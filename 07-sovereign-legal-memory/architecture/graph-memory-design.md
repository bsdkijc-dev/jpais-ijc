# Graph Memory Design

## 1. Validated Relationship Ontology
Graph traversal strictly follows validated edge types aligned with Agent 007 (`06-legal-knowledge-graph/` compatibility interface):
- `ADDRESSES_ISSUE`: Judgment → LegalIssue
- `CITES_PROVISION`: Judgment → LegalProvision
- `CONNECTED_TO`: LegalIssue → LegalProvision / TaxonomyConcept
- `INTERPRETED_BY`: LegalProvision → Judgment
- `CONTAINS_REASONING`: Judgment → JudicialReasoning
- `SUPPORTED_BY_EVIDENCE`: JudicialFinding → EvidenceItem
- `GROUNDED_IN`: Any Claim/Reasoning/Issue → SourcePassage
- `RELATES_TO_CONCEPT`: Any Entity → TaxonomyConcept
- `SUPERSEDES` / `AMENDS` / `REPEALS`: LegalProvision → LegalProvision
- `CITES_JUDGMENT`: Judgment → Judgment

## 2. Provenance on Every Hop
Every graph-derived retrieval path records:
- `start_entity_id`, `end_entity_id`, `hop_count`
- Ordered list of `(source_node, edge_type, target_node, edge_provenance_ref)`
- `verification_status` (minimum verification status along the path)
- `limitations` (e.g., if any hop traverses an `AI_SUGGESTED` or `DISPUTED` edge).
