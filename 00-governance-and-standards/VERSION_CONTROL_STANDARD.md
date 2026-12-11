# JPAIS-IJC Version Control Standard

- **Document ID**: `STD-VC-001`
- **Version**: `1.0.0`
- **Status**: `PROPOSED`
- **Owner Role**: Technical Administrator (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Establishes Semantic Versioning, Git repository hygiene, and register synchronisation rules across all JPAIS-IJC governance documents, schemas, and datasets.

## 2. Scope

Applies to all files tracked in Git and all entries in `VERSION_REGISTER.csv` and `CHANGE_LOG.md`.

## 3. Definitions

- **Semantic Versioning (`MAJOR.MINOR.PATCH`)**: `MAJOR` for breaking schema/governance changes, `MINOR` for backward-compatible additions, `PATCH` for clarifications/fixes.

## 4. Responsibilities

- **Technical Administrator** (`TO_BE_ASSIGNED`): Enforces Git branch hygiene, `.gitignore`, and tag integrity.
- **Data Steward** (`TO_BE_ASSIGNED`): Updates `VERSION_REGISTER.csv` for dataset releases.

## 5. Requirements

1. **No Secrets or Restricted Data in Git**: `.gitignore` must exclude `.env`, `P2`–`P4` data, unredacted judgments, and local DBs containing restricted records.
2. **Register Consistency**: Every dataset or standard version must match `VERSION_REGISTER.csv` (`current_version` != `previous_version` when updated).
3. **No Silent Overwrites**: Existing files must be backed up before modification.

## 6. Workflow

Feature/Change Branch -> Change Request -> Validation & Tests -> Human Review -> Merge -> Update `VERSION_REGISTER.csv` and `CHANGE_LOG.md`.

## 7. Control Mechanisms

`validation/validate_governance.py` checks version format and consistency against `VERSION_REGISTER.csv`.

## 8. Evidence Requirements

Git commit history, `CHANGE_LOG.md`, and `VERSION_REGISTER.csv`.

## 9. Exceptions

Hotfix security patches may be committed directly by the Technical Administrator with retrospective review within 24 hours.

## 10. Review Cycle

Reviewed annually.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `PROPOSED` | Initial Version Control Standard | `JPAIS-IJC-GOV-001` |
