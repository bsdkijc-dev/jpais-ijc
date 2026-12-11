# JUDGMENT METADATA STANDARD

**Status:** Provisional Technical Control — `PENDING_GOVERNANCE_APPROVAL`  
**Schema:** `schemas/judgment_metadata.schema.json` (v1.0.0)

## Core Rules
- No fabricated metadata or placeholder values resembling real case numbers or dates.
- Unavailable or unverified fields must remain `null` or `"UNMAPPED"`.
- Every important extracted field must carry `field_provenance` linking to `source_document_id`, `extraction_method`, `confidence`, and `verification_status`.
- Page-level provenance (`page`, `section`) is recorded only when established by the extraction engine.
- Original source documents and workbooks are immutable.
