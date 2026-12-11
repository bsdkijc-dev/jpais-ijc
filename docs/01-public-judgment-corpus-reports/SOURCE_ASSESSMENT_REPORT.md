# Source Assessment Report

**Status:** `PASS WITH LIMITATIONS` (`PENDING_GOVERNANCE_APPROVAL`)  
**Dataset Scope:** 2 Official Sources Assessed + 1 Synthetic Test Source (`S0_SYNTHETIC`)

## Sources Assessed
| Source ID | Institution | Domain | Permission Status | Reliability Status | Verified Technical & Terms Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SRC-MA-RI-001` | Mahkamah Agung Republik Indonesia | `putusan3.mahkamahagung.go.id` | `ACCESS_REVIEW_REQUIRED` | `VERIFIED_OFFICIAL` | `robots.txt` (`HTTP 200`) declares `Content-Signal: search=yes,ai-train=no,use=reference` and `Disallow: /` for AI training crawlers; content endpoints enforce `HTTP/2 403` Cloudflare WAF. Automated collection halted; manual/formal access only pending human legal sign-off. |
| `SRC-MK-RI-001` | Mahkamah Konstitusi Republik Indonesia | `mkri.id` | `ACCESS_REVIEW_REQUIRED` | `VERIFIED_OFFICIAL` | `robots.txt` returned `HTTP 404`; no explicit bulk-harvesting or AI-training license found. Requires human legal & `GOV-001` sign-off before any automated collection. |
| `SRC-SYN-MA-001` | Mahkamah Agung RI (Synthetic Test) | `putusan-synthetic.local` | `APPROVED_FOR_MANUAL_ACCESS` | `PROVISIONALLY_VERIFIED` | Synthetic test fixture only (`is_synthetic=1`). |

## Outstanding Human Decisions
- Formal human ratification of `00-governance-and-standards/` (`DRAFT_PENDING_HUMAN_RATIFICATION`).
- Formal legal and terms-of-use sign-off for `SRC-MA-RI-001` and `SRC-MK-RI-001`.
