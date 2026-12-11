# Privacy and Sensitive Content Rules (`PRIVACY_AND_SENSITIVE_CONTENT_RULES.md`)

1. **Eligibility Gate:** Only documents with `eligibility_status == "ELIGIBLE"` and `privacy_screening_status in ("CLEARED", "SYNTHETIC_SAFE")` may enter the annotation pipeline.
2. **Data Minimisation:** Do not extract or expose personal identifiers (NIK, phone numbers, home addresses, bank accounts, medical/health details, or juvenile identities) in public exports.
3. **Sensitive Content Flagging:** `annotation_validator.py` and `export_service.py` scan for sensitive PII patterns and `classification == "RESTRICTED"` or `"CONFIDENTIAL"`.
4. **Publication Blocking:** Restricted, confidential, or unverified (`review_status not in ("VERIFIED", "VERIFIED_WITH_CORRECTIONS")`) annotations are strictly blocked from `APPROVED_PUBLIC` exports.
5. **No External Transmission:** Source documents and annotations are never sent to external APIs or hosted LLMs.
