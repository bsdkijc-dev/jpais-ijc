# METADATA VERSIONING STANDARD

- Schema uses Semantic Versioning (`1.0.0`); major version mismatches are rejected by `check_schema_version_compatibility`.
- Every metadata record registration and human review creates an immutable snapshot in `metadata_versions` (`version_number`, `snapshot_json`, `change_reason`, `changed_by`, `changed_at`).
- Every state transition and review action is logged in `audit_logs`.
