# Source Priority & Authority Guardrail Policy

**Module:** `07-sovereign-legal-memory`  
**Status:** Active (v1.0.0)

## 1. Authority Hierarchy
Similarity scores never equal legal authority. Candidate ranking must enforce strict separation between relevance and legal authority:

1. **Primary Approved Sources (`APPROVED_PUBLIC`)**: Official public judgments, enacted statutes, judicial regulations (`PERMA`, `SEMA`), and verified source passages.
2. **Human-Verified Annotations (`VERIFIED`, `VERIFIED_WITH_CORRECTIONS`)**: Reviewer-approved factual propositions, legal issues, findings, and reasoning.
3. **Pending Review (`PENDING_HUMAN_REVIEW`)**: Structured records awaiting human sign-off; must be labeled as unverified.
4. **AI-Suggested (`AI_SUGGESTED`)**: Machine-generated candidates; strictly quarantined from outranking verified primary sources regardless of embedding similarity.
5. **Disputed / Rejected (`DISPUTED`, `REJECTED`)**: Excluded from default primary evidence; `DISPUTED` items are surfaced only in conflict-detection views with explicit warning labels.

## 2. Synthetic Data Separation
Records labeled `SYNTHETIC — NOT AN OFFICIAL LEGAL RECORD` must carry `is_synthetic: true` and `source_status: "SYNTHETIC_DEMO"` so they can never be mistaken for or mixed with `APPROVED_PUBLIC` records in production.
