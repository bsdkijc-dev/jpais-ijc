# JPAIS-IJC Security and Backup Standard

- **Document ID**: `STD-SB-001`
- **Version**: `1.0.0`
- **Status**: `RATIFIED` (project author, 2026-12-11)
- **Owner Role**: Technical Administrator (`TO_BE_ASSIGNED`)
- **Review Cycle**: Semi-Annual

---

## 1. Purpose

Establishes technical security, local storage hygiene, secret management, audit logging, and backup/recovery controls for JPAIS-IJC.

## 2. Scope

Applies to the Dell Precision 7540 workstation, local databases (SQLite/DuckDB), Git repositories, and backup media.

## 3. Definitions

- **3-2-1 Local Backup**: Three copies, two local media types (e.g., internal NVMe SSD + encrypted external drive), one offline/disconnected copy—without mandatory cloud upload of restricted judicial data.

## 4. Responsibilities

- **Technical Administrator** (`TO_BE_ASSIGNED`): Configures backups, `.gitignore`, file permissions, and secret scanning.
- **Data Steward** (`TO_BE_ASSIGNED`): Verifies integrity checksums of backed-up datasets.

## 5. Requirements

1. **Secret Management**: Never hardcode passwords, tokens, or keys; store in local `.env` (excluded via `.gitignore`) or OS keyring.
2. **Pre-Modification Backup**: Never overwrite existing files without creating a timestamped backup.
3. **Audit Logging**: Preserve append-only JSONL audit records (`reports/audit_log.jsonl`) for validation and governance checks.
4. **Encrypted Backups**: Backups containing `P1`–`P4` data must be encrypted (e.g., LUKS/GPG/7z AES-256) and never uploaded to public platforms.

## 6. Workflow

Pre-change Backup -> Execute Change -> Verify Checksum -> Update Audit Log -> Scheduled Encrypted Backup -> Quarterly Restore Test.

## 7. Control Mechanisms

`.gitignore` exclusions, SHA-256 checksum verification, and automated audit log persistence.

## 8. Evidence Requirements

Backup verification logs, restore test records, and `reports/audit_log.jsonl`.

## 9. Exceptions

None for secret exclusion or `P3`/`P4` encryption.

## 10. Review Cycle

Reviewed semi-annually.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `RATIFIED` | Initial Security and Backup Standard | `JPAIS-IJC-GOV-001` |
