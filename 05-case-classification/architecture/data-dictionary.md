# Classification Data Dictionary (`05-case-classification`)

**Version:** 1.0.0  

## Core `ClassificationRecord` Fields

| Field | Type | Description |
|---|---|---|
| `classification_id` | string (`JPAIS-CLS-XXXXXX`) | Deterministic stable identifier per `(judgment_id, dimension, concept_id, version)`. |
| `judgment_id` | string | Stable reference to judgment in Agent 002 corpus. |
| `metadata_id` | string | Stable reference to metadata record in Agent 003. |
| `classification_version` | semver string | Monotonic version (`1.0.0`, `1.0.1`); prior versions preserved in `classification_versions`. |
| `classification_dimension` | enum (8 values) | One of `legal_domain`, `case_type`, `legal_issue`, `legal_principle`, `procedural_stage`, `evidence_type`, `judicial_reasoning`, `outcome_remedy`. |
| `taxonomy_concept_id` | string | Approved Agent 005 concept ID (or compatibility stub ID). |
| `predicted_label` | string | Human-readable concept label. |
| `original_source_label` | string | Verbatim terminology from source document/metadata. |
| `classification_method` | enum | `RULE_BASED`, `TAXONOMY_BASED`, `ANNOTATION_ASSISTED`, `TEXT_ASSISTED`, `MACHINE_LEARNING`, `HYBRID_FUSION`. |
| `confidence_score` | float \| null | Automated score in `[0.0, 1.0]`. |
| `confidence_type` | enum | `MODEL_ESTIMATE`, `RULE_CONFIDENCE`, `ANNOTATION_WEIGHT`, `HUMAN_VERIFIED`. |
| `epistemic_qualifiers` | object | Stores `principle_origin`, `evidence_role`, or `outcome_category`. |
| `review_status` | enum (12 values) | Starts at `PENDING_HUMAN_REVIEW` or `NEEDS_SOURCE_REVIEW`; never auto-`VERIFIED`. |
| `is_synthetic` | boolean | `true` for synthetic pilot/test records; strictly separated from public corpus. |
