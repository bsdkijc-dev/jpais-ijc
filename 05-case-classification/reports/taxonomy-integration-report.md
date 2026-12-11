# Taxonomy Integration Report (`05-case-classification`)

**Status:** `AGENT_005_CONNECTED` (with `COMPATIBILITY_STUB` fallback for uncovered concepts)  
**Source:** `04-legal-taxonomy/data/exports/taxonomy.json` (`taxonomy_version: 1.0.0`)

## Summary
- `TaxonomyResolver(auto_discover=True)` loads **31 dimension-mapped concepts** (`JPAIS-TAX-000001`..`JPAIS-TAX-000033`) from Agent 005 (`04-legal-taxonomy/`).
- All 31 loaded Agent 005 concepts currently carry status `PROPOSED (PENDING_HUMAN_REVIEW)` in `04-legal-taxonomy/`; `05-case-classification` preserves this status verbatim and never promotes them to `APPROVED`.
- Synthetic examples (`JPAIS-TAX-900001`, `JPAIS-TAX-900002`) are excluded from the production concept pool.
- **27 compatibility stub IDs** (`TAX-*`) are crosswalked to canonical `JPAIS-TAX-*` IDs (`resolve_canonical_id()`).
- **40 compatibility stub concepts** remain active as `COMPATIBILITY_STUB` fallback for dimensions/subtypes not yet populated in `04-legal-taxonomy/` v1.0.0 (notably `legal_principle`, `legal_issue`, `outcome_remedy`, and `case_type` subtypes).
- `TaxonomyResolver` supports:
  - Exact ID lookup (`EXACT_ID`) for both `JPAIS-TAX-*` and `TAX-*`
  - Exact English and Indonesian label lookup (`EXACT_LABEL`, preferring Agent 005 concepts)
  - Synonym matching (`SYNONYM`)
  - Hierarchical parent lookup (`get_parent`)
  - Related-concept suggestions (`RELATED_NOT_EQUIVALENT`, never treated as equivalent)
