# JPAIS-IJC Data Governance Policy

- **Document ID**: `POL-DG-001`
- **Version**: `1.0.0`
- **Status**: `RATIFIED` (project author, 2026-12-11)
- **Owner Role**: Data Governance Lead (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Establishes the end-to-end 12-stage data governance lifecycle for JPAIS-IJC, defining mandatory gates, roles, and required evidence from source identification through monitoring and revision.

## 2. Scope

Applies to all datasets—publicly sourced, internal, confidential, or synthetic—ingested, processed, annotated, or released within JPAIS-IJC.

## 3. Definitions

- **Data Lifecycle**: The 12 sequential stages governing every dataset in JPAIS-IJC.
- **Lifecycle Gate**: A mandatory verification checkpoint requiring documented evidence before advancing.

## 4. Responsibilities

- **Data Governance Lead** (`TO_BE_ASSIGNED`): Policy owner and lifecycle compliance authority.
- **Data Steward** (`TO_BE_ASSIGNED`): Executes registration, metadata tracking, and quality coordination.
- **Legal and Compliance Reviewer** (`TO_BE_ASSIGNED`): Executes Stage 3 legal review.
- **Privacy Reviewer** (`TO_BE_ASSIGNED`): Executes Stage 3 privacy review.
- **Research and Annotation Reviewer** (`TO_BE_ASSIGNED`): Oversees Stage 8–9 annotation quality.
- **Publication Approver** (`TO_BE_ASSIGNED`): Grants Stage 10–11 release approval.

## 5. Requirements & 6. Workflow (12-Stage Data Lifecycle)

Every dataset must progress sequentially through the following 12 stages and produce the specified evidence:

| Stage | Lifecycle Phase | Mandatory Evidence Required |
| :--- | :--- | :--- |
| 1 | **Source Identification** | Source name, canonical URL, jurisdiction, and initial mandate/terms check |
| 2 | **Collection Assessment** | Technical feasibility, robots/rate-limit check, and collection method record |
| 3 | **Legal and Privacy Review** | Completed `privacy_assessment_template.md` and legal review status (`APPROVED` or `RESTRICTED`) |
| 4 | **Data Registration** | Validated YAML/JSON record conforming to `schemas/dataset.schema.json` |
| 5 | **Classification** | Assigned tier (`P0`–`P4` or `S0`) recorded in `DATA_CLASSIFICATION_REGISTER.csv` |
| 6 | **Metadata Extraction** | Validated records conforming to `schemas/judgment_metadata.schema.json` with SHA-256 hashes |
| 7 | **Quality Validation** | Completed `quality_assessment_template.md` and passing automated schema/duplicate checks |
| 8 | **Annotation and Enrichment** | Validated `schemas/annotation.schema.json` records with explicit content-origin labels |
| 9 | **Human Review** | Completed `human_approval_template.md` by Research/Annotation Reviewer |
| 10 | **Publication Assessment** | Completed `data_release_checklist.md` and passing `validate_governance.py` |
| 11 | **Approved Release** | Human-signed `schemas/approval.schema.json` record in `APPROVAL_REGISTER.csv` |
| 12 | **Monitoring and Revision** | Periodic audit logs, `VERSION_REGISTER.csv` updates, and withdrawal/revision triggers |

## 7. Control Mechanisms

- Automated validation (`validation/validate_dataset_registry.py`, `validation/validate_governance.py`) blocks progression if any required gate is incomplete.
- Publicly accessible judgments default to `P1` (hold pending review) until Stage 3 and Stage 11 are completed.

## 8. Evidence Requirements

All 12 stage artifacts must be traceable via `provenance_reference` and `approval_reference` in the dataset registration record.

## 9. Exceptions

Skipping stages is prohibited. Emergency withdrawal (Stage 12) may bypass forward gates to immediately restrict or retract a dataset.

## 10. Review Cycle

Reviewed annually by the Data Governance Lead.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `RATIFIED` | Initial 12-stage Data Governance Policy | `JPAIS-IJC-GOV-001` |
