# Classification Architecture Specification (`05-case-classification`)

**Version:** 1.0.0  

## 1. Pipeline Overview
1. **Ingestion (`interfaces/upstream_compatibility.py`)**: Normalizes judgment payloads (`judgment_id`, `document_id`, `metadata_id`, `metadata`, `annotations`, `full_text`, `is_synthetic`) without modifying original judgment files.
2. **Multi-Method Candidate Generation**:
   - `AnnotationAssisted`: Consumes Agent 004 annotations (prioritizing `is_verified=True`).
   - `RuleEngine`: Evaluates versioned YAML rules (`rules/rule-registry.yaml`) over metadata and statutory references using token-boundary matching.
   - `TaxonomyResolver`: Resolves exact IDs, English/Indonesian labels, synonyms, and parent hierarchies without conflating `related_concepts` as equivalent.
   - `BM25ConceptRanker`: Local Indonesian normalization and BM25 similarity scoring.
   - `LocalNaiveBayesClassifier`: Optional local ML baseline restricted strictly to `is_human_verified=True` training records.
3. **Fusion & Ranking (`CandidateRanker`)**: Ranks candidates per dimension, enforces single-label (`case_type`, `procedural_stage`) vs. multi-label (`legal_domain`, `legal_issue`, `legal_principle`, `evidence_type`, `judicial_reasoning`, `outcome_remedy`), and logs method disagreements.
4. **Source Grounding (`EvidenceLinker`)**: Extracts exact character offsets and hashes; never fabricates page numbers; marks substantive dimensions without passages as `NEEDS_SOURCE_REVIEW`.
5. **Explanation & Human Review (`ExplanationEngine`, `ReviewManager`)**: Generates structured explanations and queues records as `PENDING_HUMAN_REVIEW`. Only authorised human reviewers can transition records to `VERIFIED` or `VERIFIED_WITH_CORRECTIONS`.
6. **Persistence (`ClassificationDatabase`)**: 19-table SQLite operational store with foreign keys, indexes, append-only `classification_versions`, `review_decisions`, and `audit_logs`.
