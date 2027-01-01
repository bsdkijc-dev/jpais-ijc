# JPAIS-IJC Data Quality Standard

- **Document ID**: `STD-DQ-001`
- **Version**: `1.0.0`
- **Status**: `RATIFIED` (project author, 2026-12-11)
- **Owner Role**: Independent Quality Reviewer (`TO_BE_ASSIGNED`)
- **Review Cycle**: Annual

---

## 1. Purpose

Defines quantitative and qualitative quality gates—completeness, uniqueness, schema validity, consistency, and accuracy—before any dataset advances to review or release.

## 2. Scope

Applies to all datasets, metadata records, annotations, and benchmark suites in JPAIS-IJC.

## 3. Definitions

- **Quality Gate**: Minimum threshold required to transition `quality_status` to `PASSED`.

## 4. Responsibilities

- **Independent Quality Reviewer** (`TO_BE_ASSIGNED`): Evaluates quality reports and signs `templates/quality_assessment_template.md`.
- **Data Steward** (`TO_BE_ASSIGNED`): Remediates detected defects prior to re-submission.

## 5. Requirements

1. **100% Schema Validity**: Zero JSON Schema validation errors.
2. **Zero Duplicate Identifiers**: Unique `dataset_id`, `judgment_id`, `annotation_id`, and `provenance_id`.
3. **Referential Integrity**: All `provenance_reference` and `judgment_id` foreign keys must resolve.
4. **Version Consistency**: Dataset version must match `VERSION_REGISTER.csv`.

## 6. Workflow

Run `validate_schemas.py` & `validate_dataset_registry.py` -> Complete `quality_assessment_template.md` -> Independent Quality Reviewer Sign-off.

## 7. Control Mechanisms

Automated validation scripts return non-zero exit codes on quality failures.

## 8. Evidence Requirements

Validation execution logs, pytest results, and signed quality assessment checklist.

## 9. Exceptions

Known source-level missing attributes in historical courts may be documented as `PASS_WITH_LIMITATIONS` only if mandatory schema fields remain valid.

## 10. Review Cycle

Reviewed annually.

## 11. Change History

| Version | Date | Status | Summary | Author |
| :--- | :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-11` | `RATIFIED` | Initial Data Quality Standard | `JPAIS-IJC-GOV-001` |
