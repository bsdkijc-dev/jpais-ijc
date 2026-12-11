# Annotation Versioning Standard (`ANNOTATION_VERSIONING_STANDARD.md`)

1. **Immutable History:** Historical annotations are never overwritten in place. Every edit creates a new row in `annotation_versions` with `version_number`, `previous_payload_json`, `new_payload_json`, `changed_by`, `change_reason`, and `changed_at`.
2. **Schema Versioning:** Every annotation carries `schema_version` (currently `"1.0"`).
3. **Status Transitions:** All status transitions are logged in `audit_logs` with actor identity and timestamp.
