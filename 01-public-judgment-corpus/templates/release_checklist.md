# Corpus Release Checklist

- **Export / Release ID:** 
- **Classification:** `S0_SYNTHETIC` | `PUBLIC_PROVISIONAL` | `PUBLIC_VERIFIED`
- **Governance Status:** `PENDING_GOVERNANCE_APPROVAL`

## Mandatory Gates
- [ ] All included records have `document_integrity_status = VALID`
- [ ] All included records have `provenance_verified = 1`
- [ ] Zero `RESTRICTED` or `CONFIDENTIAL_QUARANTINE` records included
- [ ] Zero `NOT_SCREENED` or `FLAGGED_FOR_REVIEW` records included
- [ ] Human review records (`REV-*`) linked for all included documents
- [ ] Export manifest generated with SHA-256 file hashes
- [ ] Automated tests (`pytest`) passing
