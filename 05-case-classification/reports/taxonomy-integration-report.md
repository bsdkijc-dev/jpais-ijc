# Taxonomy Integration Report (`05-case-classification`)

**Status:** `COMPATIBILITY_STUB_ACTIVE` (Pending `04-legal-taxonomy/` from Agent 005)  

## Summary
- Because `04-legal-taxonomy/` is not present in the local repository, `TaxonomyResolver` loads compatibility concept registries from `dimensions/*/concepts.yaml` (`taxonomy_version: 0.1.0-compat`).
- No governed legal concepts are independently redefined; every concept is tagged `approval_status: COMPATIBILITY_STUB`.
- `TaxonomyResolver` supports:
  - Exact ID lookup (`EXACT_ID`)
  - Exact English and Indonesian label lookup (`EXACT_LABEL`)
  - Synonym matching (`SYNONYM`)
  - Hierarchical parent lookup (`get_parent`)
  - Related-concept suggestions (`RELATED_NOT_EQUIVALENT`, never treated as equivalent)
- Once Agent 005 delivers `04-legal-taxonomy/`, passing `external_taxonomy_path` to `TaxonomyResolver` switches `using_compatibility_stub` to `False`.
