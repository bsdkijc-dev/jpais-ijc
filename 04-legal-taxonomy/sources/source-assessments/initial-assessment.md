# Initial Legal Source Assessment

**Assessment Date:** 2026-12-11  
**Status:** OFFLINE_INITIAL_REGISTRY  

Because the workstation operates offline without local copies of JDIH BPK, Peraturan.go.id, or Mahkamah Agung RI statutory PDFs mounted in the sandbox, all statutory sources in `source-registry.yaml` (`JPAIS-SRC-0001` through `JPAIS-SRC-0008`) are marked `verification_status: UNVERIFIED` and `reviewer_decision: PENDING_HUMAN_REVIEW`.

In accordance with `governance/legal-source-policy.md`:
- No concept referencing an `UNVERIFIED` source may be promoted to `APPROVED` or `ACTIVE`.
- Once official statutory PDFs are placed in a local verified directory and hashed (SHA-256), a human reviewer may update `verification_status` to `VERIFIED`.

## Update, 2027-01-01 (taxonomy 1.1.0)

An AI assistant compared the cited articles of UU 20/2025 and UU 48/2009 with published texts, checked the status of UU 1/2023 and UU 8/1981 on the BPK site, and compared the Civil Code articles with secondary sources. These sources are marked `TEXT_CHECKED_BY_AI` or `SECONDARY_SOURCE_CHECKED_BY_AI`.

- This is not human verification: `reviewer_decision` stays `PENDING_HUMAN_REVIEW`, no PDF was hashed, and the approval rule above still requires `VERIFIED`.
- UU 8/1981 (`JPAIS-SRC-0003`) is `REPEALED` and replaced by UU 20/2025 (`JPAIS-SRC-0009`). It stays in the registry, because older decisions must be read under the law in force at the time.
