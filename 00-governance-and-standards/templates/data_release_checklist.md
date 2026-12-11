# JPAIS-IJC Data Release Checklist

- **Dataset ID**: `________________`
- **Dataset Version**: `________________`
- **Classification**: `P0` / `S0` (circle one; `P1`–`P4` cannot be released)
- **Submitted By**: Data Steward (`TO_BE_ASSIGNED`)

## Mandatory Pre-Release Gates

- [ ] **1. Source & Provenance Verified**: `source`, `source_url`, `source_hash` (SHA-256), and `provenance_reference` are complete and validated.
- [ ] **2. Classification Confirmed**: Classification is explicitly `P0` (Public Approved) or `S0` (Synthetic).
- [ ] **3. Quality Validation Passed**: `validate_schemas.py` and `validate_dataset_registry.py` exited with code `0`; zero duplicate IDs.
- [ ] **4. Legal Review Approved**: Legal and Compliance Reviewer signed off (`legal_review_status == APPROVED`).
- [ ] **5. Privacy Review Approved**: Privacy Reviewer signed off (`privacy_review_status == APPROVED` or `NOT_APPLICABLE_SYNTHETIC`).
- [ ] **6. Annotation & AI Labelling Verified**: Any AI-assisted fields carry origin labels and non-authoritative disclaimer.
- [ ] **7. Version Register Synchronised**: `VERSION_REGISTER.csv` and `CHANGE_LOG.md` updated.
- [ ] **8. Human Publication Approval**: Publication Approver recorded `APPROVED` in `APPROVAL_REGISTER.csv`.

**Publication Approver Signature / Role**: `TO_BE_ASSIGNED`  
**Date**: `YYYY-MM-DD`
