# Proposed Compatibility Layer (Upstream Dependency Gap Mitigation)

**Status:** PROPOSED — NOT FORMALLY ADOPTED  
**Created:** 2026-12-11

Because upstream directories `00-governance-and-standards/`, `01-public-judgment-corpus/`, `02-judgment-metadata/`, and `03-legal-annotation/` are absent from the current local workspace, `04-legal-taxonomy/` defines this compatibility contract:

1. **Module `00-governance-and-standards`:** Assumed data classification tiers `S0_SYNTHETIC` (synthetic test data) and `S1_PUBLIC` (verified public legal taxonomy). No confidential judgment data (`S2+`) is permitted in `04-legal-taxonomy/`.
2. **Module `01-public-judgment-corpus`:** Corpus IDs referenced in mapping examples use synthetic placeholder format `CORPUS-SYN-XXXXXX` until real corpus IDs are mounted.
3. **Module `02-judgment-metadata`:** `metadata_taxonomy_links` table binds `(metadata_record_id, metadata_field, concept_id, mapping_confidence, review_status)` without modifying `02-judgment-metadata/` files.
4. **Module `03-legal-annotation`:** `annotation_taxonomy_links` table binds `(annotation_id, annotation_label, concept_id, mapping_type, review_status)` without modifying `03-legal-annotation/` files.
5. **Downstream Modules `05`–`10`:** Stable `JPAIS-TAX-XXXXXX` IDs, JSON/YAML/CSV/RDF exports, and Neo4j-ready node/edge contracts are provided in `data/exports/` and `README.md`.
