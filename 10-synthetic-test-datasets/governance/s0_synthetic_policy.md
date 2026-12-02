# S0_SYNTHETIC Data Governance & Privacy Policy

**Classification Tier:** `S0` (`S0_SYNTHETIC`)  
**Owner:** JPAIS-IJC Micro-Agent 011 (`10-synthetic-test-datasets/`)

## 1. Non-Negotiable Rules
1. Every synthetic record, document, node, edge, and benchmark item MUST carry `classification = "S0_SYNTHETIC"`.
2. All identifiers MUST use strictly fictional prefixes:
   - Case IDs: `SYN-CASE-*`
   - Judgment IDs: `SYN-JDG-*`
   - Court IDs: `SYN-COURT-*`
   - Party IDs: `SYN-PARTY-*`
   - Email / Web Domains: `*.example.invalid`
3. **Zero Real PII:** Never include real personal names, 16-digit NIKs, real addresses, Indonesian phone numbers (`+62`/`08...`), bank account numbers, or unredacted excerpts from real Indonesian court decisions.
4. **No Real Law Fabrication:** Never fabricate real statutes, regulations, PERMA, SEMA, or binding judicial precedents (*yurisprudensi*). Any fictional rule required to test legal reasoning MUST start with:
   `SYNTHETIC_ILLUSTRATIVE_RULE — NOT REAL LAW`
5. **Mandatory Judgment Watermark:** Every synthetic judgment text MUST include the exact header:
   `SYNTHETIC FICTIONAL TEST DOCUMENT — NOT AN ACTUAL COURT DECISION`
6. **No Fake Official Seals:** Never generate fake court seals, Garuda emblems, digital signatures, or institutional approval stamps.
7. **No Real-to-Synthetic Conversion:** Never convert `P0`–`P4` real court judgments into `S0` by masking names.

## 2. Validation Modes
- **STRICT MODE:** Fails immediately on any JSON Schema error, foreign-key violation, temporal inconsistency, missing provenance, missing watermark, or PII-pattern match.
- **EXPERIMENT MODE:** Permits intentional corruptions ONLY when explicitly tagged `S0_NEGATIVE_FIXTURE` with a declared `expected_validator_result`, and isolates them inside `datasets/negative_test_fixtures/`.
