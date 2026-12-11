# Privacy Screening Protocol

Automated screening (`processing/privacy_risk_scanner.py`) is a preliminary gate that detects potential:
- National ID numbers (NIK / KTP)
- Telephone numbers and email addresses
- Residential addresses (`Jl.`, `RT/RW`)
- Financial account numbers and NPWP
- Child or minor information (`anak di bawah umur`, `korban anak`)
- Protected witness indicators (`saksi pelapor`, `LPSK`)
- Confidential attachments (`lampiran rahasia`)

## Mandatory Rules
- Flagged documents receive `FLAGGED_FOR_REVIEW` and are quarantined (`quarantined = 1`).
- Unflagged documents still require human review (`HUMAN_REVIEW_REQUIRED`).
- Automated scanning never establishes publication safety and never auto-redacts original court documents.
