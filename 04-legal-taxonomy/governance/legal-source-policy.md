# Legal Source & Provenance Policy

**Status:** PROPOSED  
**Version:** 1.0.0

## 1. Authoritative Source Hierarchy
1. Official Indonesian legislation databases (e.g., JDIH BPK, Peraturan.go.id, JDIH Mahkamah Agung RI).
2. Official Supreme Court of Indonesia (*Mahkamah Agung RI*) publications (PERMA, SEMA, Yurisprudensi).
3. Official Constitutional Court (*Mahkamah Konstitusi RI*) and other court websites.
4. Official legal documents and judicial regulations.
5. Officially published judgments.
6. Authoritative academic or institutional publications (explanatory context only).

## 2. Zero-Fabrication Rule
- Never fabricate legislation numbers, article numbers, effective dates, or URLs.
- If a source has not been verified offline/locally, record `verification_status: UNVERIFIED` and `review_status: NEEDS_LEGAL_REVIEW`.
- `TEXT_CHECKED_BY_AI` and `SECONDARY_SOURCE_CHECKED_BY_AI` record an AI comparison only. They never replace `VERIFIED`.

## 3. Repealed Sources
- A repealed source stays in the registry with `legal_status: REPEALED` and `replaced_by`.
- The validator warns (`REPEALED_LEGAL_SOURCE`) when a current concept still cites it.
