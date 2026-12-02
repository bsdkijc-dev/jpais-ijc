# JPAIS-IJC Legal Knowledge Graph Ontology Specification

**Version:** 1.0.0  
**Module:** `06-legal-knowledge-graph/`

## 1. Design Philosophy
The JPAIS-IJC Legal Knowledge Graph models **what verified sources establish**, not unverified AI inferences. Every substantive assertion is anchored to a `SourcePassage`, verified `Annotation`, or official `LegalInstrument`.

## 2. Node Taxonomy (27 Core Types)
- **Institutional & Case Context:** `Judgment`, `Court`, `CourtLevel`, `Jurisdiction`, `LegalDomain`, `CaseType`, `ProceduralStage`, `JudicialOutcome`, `Remedy`, `JudgeReference`, `PartyRole`.
- **Legal Concepts & Norms:** `LegalIssue`, `LegalConcept`, `LegalPrinciple`, `LegalDoctrine`, `LegalProvision`, `LegalInstrument`, `TaxonomyConcept`, `Classification`.
- **Evidentiary & Reasoning Layer:** `FactualProposition`, `EvidenceItem`, `JudicialReasoning`, `JudicialFinding`, `LegalArgument`.
- **Provenance Layer:** `SourcePassage`, `Annotation`, `LegalSource`.

## 3. Epistemic & Evidentiary Distinctions
- **FactualProposition (`fact_category`):** Strictly separates `ALLEGED`, `ADMITTED`, `DISPUTED`, `EVIDENTIARY`, `JUDICIALLY_ESTABLISHED`, `ANNOTATOR_INTERPRETATION`, and `AI_SUGGESTED`.
- **EvidenceItem (`evidentiary_status`):** Strictly separates `MENTIONED`, `SUBMITTED`, `ADMITTED`, `CHALLENGED`, `ASSESSED`, and `REJECTED`.
- **Inter-Judgment Relationships:** `CITES_JUDGMENT` (citation), `REFERS_TO_JUDGMENT` (reference), `REVIEWS_DECISION` (procedural review), and `OVERRULES_OR_DISTINGUISHES` (precedential treatment) are distinct relationship types; citation alone never implies binding precedent.

## 4. Temporal Model
`LegalInstrument` and `LegalProvision` carry `effective_from` and `effective_until` ISO-8601 dates. Structural legal evolution is represented via `AMENDS`, `REPEALS`, `REPLACES`, and `SUPERSEDES`. Relationship instances also support `valid_from` and `valid_until`.

## 5. Provenance Model Trade-offs
We store provenance directly on relationship edges (`relationship_id`, `source_passage_id`, `source_document_id`, `source_hash`, `assertion_origin`, `verification_status`, `confidence_score`, `extraction_method`, `reviewer_reference`, `created_at`) rather than introducing intermediate reification nodes for every edge. This keeps Cypher queries readable and performant on 64 GB RAM hardware while preserving full 1-to-1 auditability via `SourcePassage` nodes.
