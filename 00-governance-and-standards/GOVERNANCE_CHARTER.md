# JPAIS-IJC Governance Charter

- **Document ID**: `GOV-CHR-001`
- **Version**: `1.0.0`
- **Status**: `RATIFIED` (project author, 2026-12-11)
- **Owner Role**: Project Governance Lead (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual or upon major institutional, legal, or architectural change

---

## 1. Purpose

This Charter establishes the institutional governance framework, decision rights, accountability structure, and oversight rules for **JPAIS-IJC — Judicial Transparency & Legal Intelligence**. It ensures all judicial datasets, legal annotations, knowledge graphs, sovereign legal memory, and AI-assisted analytical outputs remain sovereign, lawful, privacy-preserving, reproducible, and subject to human authority.

## 2. Scope

Applies to all directories, datasets, schemas, scripts, models, documentation, and outputs under `jpais-ijc/`, including upstream governance (`00-governance-and-standards/`) and downstream processing, knowledge graph, memory, evaluation, transparency, and synthetic benchmark modules.

## 3. Definitions

- **JPAIS-IJC**: Judicial Policy Analyst AI Suite — Indonesia Judicial Corpus, a sovereign, open-standard judicial intelligence infrastructure.
- **Proposed Role**: A functional governance responsibility defined by this Charter; not a claim of formal institutional appointment until designated.
- **Human Approval Gate**: A mandatory checkpoint requiring explicit, documented human sign-off before a dataset, standard, or release advances.
- **S0 Synthetic Data**: Artificially generated test records containing zero real personal or confidential judicial data.

## 4. Mission and Governance Objectives

- **Mission**: Build an auditable, evidence-based, privacy-preserving, open-standard, and human-governed judicial data infrastructure in the public interest.
- **Objectives**:
  1. Enforce strict separation between public, restricted, confidential, and synthetic data.
  2. Prevent fabricated judicial records, fabricated citations, or unauthorised institutional representation.
  3. Ensure AI-assisted outputs are clearly labelled as analytical assistance, never authoritative judicial determinations.
  4. Guarantee end-to-end provenance, reproducibility, and human accountability.

## 5. Roles and Responsibilities

All role assignments remain `TO_BE_ASSIGNED` pending formal human designation:

| Proposed Role | Assignment Status | Core Governance Mandate |
| :--- | :--- | :--- |
| **Project Governance Lead** | `TO_BE_ASSIGNED` | Overall charter stewardship, escalation resolution, and governance alignment |
| **Data Governance Lead** | `TO_BE_ASSIGNED` | Lifecycle enforcement, classification oversight, and policy compliance |
| **Data Steward** | `TO_BE_ASSIGNED` | Dataset registration, metadata completeness, and operational record maintenance |
| **Legal and Compliance Reviewer** | `TO_BE_ASSIGNED` | Statutory legality, republication rights, and institutional mandate verification |
| **Privacy Reviewer** | `TO_BE_ASSIGNED` | PII/sensitive-data assessment, minimisation, and anonymisation adequacy |
| **Technical Administrator** | `TO_BE_ASSIGNED` | Local infrastructure security, access controls, backups, and validation tooling |
| **Research and Annotation Reviewer** | `TO_BE_ASSIGNED` | Legal annotation accuracy, taxonomy alignment, and origin-labelling verification |
| **Publication Approver** | `TO_BE_ASSIGNED` | Final human sign-off for dataset release (`HUMAN_APPROVED` -> `RELEASED`) |
| **Independent Quality Reviewer** | `TO_BE_ASSIGNED` | Independent audit of quality metrics, reproducibility, and validation reports |

## 6. Requirements (Decision Rights & Approval Authority)

1. **No Self-Approval**: The submitter of a dataset, change request, or annotation batch must not act as its final approver.
2. **No Automated Publication Approval**: Software validation scripts may block a release when controls fail, but must never grant `HUMAN_APPROVED` or `RELEASED` status.
3. **Institutional Non-Representation**: No document or output may claim official court endorsement or judicial authority without verified written mandate.

## 7. Workflow & Escalation Procedures

1. **Operational Issues**: Raised to the **Data Steward** and **Technical Administrator**.
2. **Classification, Privacy, or Legal Conflicts**: Escalated to **Legal and Compliance Reviewer** and **Privacy Reviewer**; processing of affected records halts immediately.
3. **Unresolved Disputes or Incidents**: Escalated to **Data Governance Lead** and **Project Governance Lead** for formal disposition and documented decision.

## 8. Control Mechanisms

- `GOVERNANCE_REGISTER.csv` tracks ownership, review status, and approval status of all governance artifacts.
- `APPROVAL_REGISTER.csv` records every human decision, conditions, and evidence references.
- `validation/validate_governance.py` enforces structural and gate compliance prior to any release.

## 9. Evidence Requirements

- Signed or logged human approval records (`schemas/approval.schema.json`) for every charter, policy, standard, and dataset release.
- Documented escalation logs and incident reports when exceptions or conflicts arise.

## 10. Exceptions

Exceptions to this Charter require written justification, risk assessment in `RISK_REGISTER.md`, time-bound expiry, and joint sign-off by the **Project Governance Lead**, **Legal and Compliance Reviewer**, and **Privacy Reviewer**.

## 11. Review Cycle

Reviewed annually, or immediately following any regulatory change, security incident, or major architectural update.

## 12. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `RATIFIED` | Initial baseline Governance Charter drafted for human review | `JPAIS-IJC-GOV-001` |
