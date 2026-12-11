# JPAIS-IJC Validation Report

- **Document ID**: `RPT-VAL-001`
- **Version**: `1.0.0`
- **Status**: `DRAFT`
- **Execution Date**: `2026-12-11`
- **Execution Environment**: Debian GNU/Linux 12 (bookworm), Python `3.11.2`, pytest `9.2.0`

---

## 1. Exact Commands Executed

```bash
cd jpais-ijc/00-governance-and-standards
python3 validation/validate_schemas.py
python3 validation/validate_dataset_registry.py
python3 validation/validate_provenance.py
python3 validation/validate_governance.py
pytest tests/ -v
```

## 2. Actual Observed Outputs

### Validation Scripts
- `python3 validation/validate_schemas.py` -> Exit `0`: `PASS: All JSON schemas, YAML templates, and synthetic examples validated successfully.`
- `python3 validation/validate_dataset_registry.py` -> Exit `0`: `PASS: Dataset registry and judgment metadata checks passed.`
- `python3 validation/validate_provenance.py` -> Exit `0`: `PASS: All provenance records and references validated.`
- `python3 validation/validate_governance.py` -> Exit `0`: `PASS: All governance registers, schemas, provenance, and publication controls passed.`

### Automated Test Suite (`pytest tests/ -v`)
```text
============================= test session starts ==============================
platform linux -- Python 3.11.2, pytest-9.2.0, pluggy-1.7.0 -- /usr/bin/python3
collected 19 items

tests/test_approval_controls.py::test_automated_approval_rejected PASSED [  5%]
tests/test_approval_controls.py::test_invalid_approval_record_missing_evidence PASSED [ 10%]
tests/test_approval_controls.py::test_missing_human_approval_blocks_release PASSED [ 15%]
tests/test_approval_controls.py::test_audit_record_generation PASSED     [ 21%]
tests/test_classification.py::test_invalid_classification_rejected PASSED [ 26%]
tests/test_classification.py::test_restricted_dataset_accidentally_marked_released_blocked PASSED [ 31%]
tests/test_classification.py::test_synthetic_data_correctly_labelled PASSED [ 36%]
tests/test_provenance.py::test_valid_provenance_passes PASSED            [ 42%]
tests/test_provenance.py::test_missing_provenance_rejected PASSED        [ 47%]
tests/test_provenance.py::test_unresolved_provenance_rejected PASSED     [ 52%]
tests/test_publication_controls.py::test_missing_legal_review_blocks_release PASSED [ 57%]
tests/test_publication_controls.py::test_missing_privacy_review_blocks_release PASSED [ 63%]
tests/test_publication_controls.py::test_unapproved_publication_blocks_release PASSED [ 68%]
tests/test_publication_controls.py::test_incorrect_version_history_detected PASSED [ 73%]
tests/test_schemas.py::test_all_schemas_and_examples_pass PASSED         [ 78%]
tests/test_schemas.py::test_valid_dataset_registration PASSED            [ 84%]
tests/test_schemas.py::test_missing_dataset_source_rejected PASSED       [ 89%]
tests/test_schemas.py::test_duplicate_judgment_identifier_rejected PASSED [ 94%]
tests/test_schemas.py::test_invalid_annotation_schema_rejected PASSED    [100%]

============================== 19 passed in 0.12s ==============================
```

## 3. Failed Tests & Limitations

- **Failed Tests**: `0` (all 19 tests passed).
- **Limitations**:
  1. Validation was executed inside the Debian 12 sandbox VM (`Python 3.11.2`) rather than directly on the physical Dell Precision 7540 Ubuntu Desktop hardware.
  2. All tested records are `S0` synthetic fixtures; no real court datasets were ingested or tested.
  3. Optional Streamlit governance dashboard was not built in this baseline phase.

## 4. Corrective Actions

- Re-run the exact validation commands above on the target Dell Precision 7540 Ubuntu Desktop after cloning/copying `jpais-ijc/00-governance-and-standards/`.
- Appoint human role holders to replace `TO_BE_ASSIGNED` before promoting any document from `PROPOSED` to `APPROVED`.
