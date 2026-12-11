# JPAIS-IJC Data Access Control Standard

- **Document ID**: `STD-DAC-001`
- **Version**: `1.0.0`
- **Status**: `PROPOSED`
- **Owner Role**: Technical Administrator (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Establishes least-privilege access controls, storage segregation, and authorisation rules for local JPAIS-IJC environments.

## 2. Scope

Applies to all local workstations (including Dell Precision 7540 Ubuntu Desktop), local databases (SQLite, DuckDB), file directories, and Git repositories.

## 3. Definitions

- **Least Privilege**: Granting users and scripts only the minimum permissions required for their assigned role.
- **Segregated Storage**: Physical or logical directory separation between `P0`/`S0` and `P1`–`P4` data.

## 4. Responsibilities

- **Technical Administrator** (`TO_BE_ASSIGNED`): Configures OS permissions, directory isolation, and `.gitignore` enforcement.
- **Data Governance Lead** (`TO_BE_ASSIGNED`): Approves access matrices per role.

## 5. Requirements

1. **Tiered Access**:
   - `P0` / `S0`: Readable by all project roles after validation.
   - `P1`: Accessible only to Data Steward, Legal/Privacy Reviewers, and Technical Administrator.
   - `P2`: Restricted to internal project roles.
   - `P3` / `P4`: Encrypted/isolated local directories (`chmod 700`), accessible only with explicit time-bound authorisation.
2. **No Secrets in Code**: Credentials, API keys, and tokens must never be stored in source files or Git history.
3. **Local-First Execution**: No external network transmission of `P1`–`P4` records.

## 6. Workflow

Access requests -> Role verification -> Privacy/Legal clearance (for `P3`/`P4`) -> Technical Administrator provisioning -> Periodic access review.

## 7. Control Mechanisms

OS filesystem permissions (`chmod`/`chown`), `.gitignore` exclusion rules, and audit logging of access changes.

## 8. Evidence Requirements

Access approval records and periodic permission audit logs.

## 9. Exceptions

Emergency administrative access for incident containment must be logged and reviewed within 24 hours.

## 10. Review Cycle

Reviewed semi-annually for `P3`/`P4` access; annually for general policy.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `PROPOSED` | Initial Data Access Control Standard | `JPAIS-IJC-GOV-001` |
