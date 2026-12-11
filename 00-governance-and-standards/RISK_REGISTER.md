# JPAIS-IJC Governance Risk Register

- **Document ID**: `REG-RSK-001`
- **Version**: `1.0.0`
- **Status**: `PROPOSED`
- **Owner Role**: Project Governance Lead (`TO_BE_ASSIGNED`)
- **Review Cycle**: Quarterly

---

## 1. Purpose

Identifies, scores, and tracks key legal, privacy, technical, AI, and operational risks for JPAIS-IJC governance, along with mandatory mitigations.

## 2. Scope

Covers all governance layers (A–E), local workstation operations, and downstream dataset pipelines.

## 3. Definitions

- **Risk Level**: Combined assessment of Likelihood (Low/Medium/High) and Impact (Low/Medium/High/Critical).

## 4. Responsibilities

- **Project Governance Lead** (`TO_BE_ASSIGNED`): Owns risk register reviews.
- **All Role Owners** (`TO_BE_ASSIGNED`): Report new risks and execute assigned mitigations.

## 5. Requirements (Active Risk Matrix)

| Risk ID | Risk Description | Likelihood | Impact | Mitigation Controls | Owner Role | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `RSK-001` | Unredacted PII in publicly scraped judgments (`P1`) accidentally published as `P0` | Medium | Critical | Default `P1` hold; mandatory Privacy Review; `validate_governance.py` gate | Privacy Reviewer (`TO_BE_ASSIGNED`) | `OPEN_MITIGATED` |
| `RSK-002` | AI-generated legal analysis presented as authoritative judicial decision | Medium | High | `content_origin` enum; mandatory AI disclaimer; human annotation review | Research & Annotation Reviewer (`TO_BE_ASSIGNED`) | `OPEN_MITIGATED` |
| `RSK-003` | Secrets, `.env`, or `P3`/`P4` local DBs committed to Git | Low | Critical | `.gitignore` exclusions; no secrets in code; pre-commit hygiene | Technical Administrator (`TO_BE_ASSIGNED`) | `OPEN_MITIGATED` |
| `RSK-004` | Fabricated citations or synthetic records mixed with real court data | Low | Critical | Strict `S0` labelling; SHA-256 source hashing; provenance verification | Data Steward (`TO_BE_ASSIGNED`) | `OPEN_MITIGATED` |
| `RSK-005` | Governance roles remain `TO_BE_ASSIGNED`, delaying formal approvals | High | Medium | Block `RELEASED` status until human roles are formally appointed | Project Governance Lead (`TO_BE_ASSIGNED`) | `OPEN_ACTION_REQUIRED` |
| `RSK-006` | Local workstation SSD failure or accidental file overwrite | Low | High | Pre-modification backups; encrypted 3-2-1 local backups | Technical Administrator (`TO_BE_ASSIGNED`) | `OPEN_MITIGATED` |

## 6. Workflow

Risk Identified -> Scored -> Mitigation Assigned -> Monitored Quarterly -> Closed or Escalated.

## 7. Control Mechanisms

Quarterly review by Project Governance Lead and automated pre-release gate checks.

## 8. Evidence Requirements

Updated risk register entries and incident/audit logs.

## 9. Exceptions

Accepted risks require written sign-off from Project Governance Lead and Legal/Privacy Reviewers.

## 10. Review Cycle

Reviewed quarterly.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `PROPOSED` | Initial Governance Risk Register | `JPAIS-IJC-GOV-001` |
