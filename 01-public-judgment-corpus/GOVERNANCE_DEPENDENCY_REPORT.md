# Governance Dependency Report (`GOV-001` Not Present)

**Status:** `PENDING_GOVERNANCE_APPROVAL`  
**Inspected Path:** `jpais-ijc/00-governance-and-standards/` (Not Found)

## 1. Dependency Finding
An inspection of the `jpais-ijc` repository confirmed that `00-governance-and-standards/` (Governance Agent 001) has not been completed or mounted. Per the dependency rule, this module does **not** invent replacement institutional policies.

## 2. Missing Upstream Governance Artifacts
The following expected `GOV-001` standards are unavailable and marked `PENDING_GOVERNANCE_APPROVAL`:
- `GOVERNANCE_CHARTER.md`
- `DATA_GOVERNANCE_POLICY.md`
- `DATA_CLASSIFICATION_STANDARD.md`
- `JUDGMENT_COLLECTION_STANDARD.md`
- `PRIVACY_AND_ANONYMISATION_STANDARD.md`
- `PROVENANCE_AND_TRACEABILITY_STANDARD.md`
- `DATA_QUALITY_STANDARD.md`
- `DATASET_PUBLICATION_STANDARD.md`
- `SECURITY_AND_BACKUP_STANDARD.md`
- `HUMAN_REVIEW_AND_APPROVAL_STANDARD.md`

## 3. Conservative Provisional Controls Applied
Until `GOV-001` is formally approved:
1. Automated bulk collection is disabled by default (`dry_run=True`, `ACCESS_REVIEW_REQUIRED` on `putusan3.mahkamahagung.go.id`).
2. All documents require human privacy review before downstream eligibility (`Agent 003` / `02-judgment-metadata`).
3. No real-world unredacted judicial documents are stored in version control or exported publicly.
4. Technical validation (`pytest`, `jsonschema`) never substitutes for human or governance approval.
