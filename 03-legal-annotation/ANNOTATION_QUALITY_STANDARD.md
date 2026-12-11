# Annotation Quality Standard (`ANNOTATION_QUALITY_STANDARD.md`)

Quality is measured across **six independent dimensions** (never collapsed into a single unexplained score):

1. **Completeness (`completeness_score`):** Presence of required ontology fields and expected core annotation types for the judgment.
2. **Source Fidelity (`source_fidelity_score`):** Proportion of annotations with valid, hash-verified `source_text` and non-fabricated coordinates.
3. **Classification Consistency (`classification_consistency_score`):** Adherence to controlled vocabularies and absence of category conflation (e.g. allegation vs. finding).
4. **Provenance Completeness (`provenance_completeness_score`):** Presence of `document_id`, `judgment_id`, `extraction_method`, `source_text_hash`, and `verification_status`.
5. **Reviewer Agreement (`reviewer_agreement_score`):** Independent inter-annotator agreement (percentage agreement / Cohen's kappa / Fleiss' kappa) where multi-annotator data exists.
6. **Extraction Reliability (`extraction_reliability_score`):** Proportion of candidate extractions confirmed without rejection or major correction.
