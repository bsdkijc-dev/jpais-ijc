# Versioning Standard

- Schema and export formats follow semantic versioning (`1.0.0`).
- Document-level changes are tracked in `document_versions` with monotonically increasing `version_number`, `previous_version_id` linkage, `storage_tier`, `sha256`, and `change_reason`.
- Original documents (`storage_tier = ORIGINAL`, `version_number = 1`) are immutable.
- All version additions are recorded in the append-only `audit_logs` table.
