# Human Review Policy (`05-case-classification`)

**Version:** 1.0.0  

## 1. Mandatory Human-in-the-Loop Controls
1. **No Auto-Verification**: Automated pipelines may only produce `CANDIDATE_GENERATED` or `PENDING_HUMAN_REVIEW` records.
2. **Reviewer Identity Integrity**: Reviewer identifiers (`reviewer_id`) must be explicitly supplied by an authenticated human session. The system must never invent, spoof, or default reviewer identities.
3. **Decision-Before-Assistance**: Reviewers inspect the judgment reference, supporting passage, and taxonomy definition before finalizing a decision.
4. **Supported Reviewer Actions**:
   - `ACCEPT` -> transitions status to `VERIFIED`
   - `CORRECT` -> records corrected taxonomy concept/label, transitions status to `VERIFIED_WITH_CORRECTIONS` (retaining original AI candidate in version history)
   - `REJECT` -> transitions status to `REJECTED`
   - `DISPUTE` -> transitions status to `DISPUTED`
   - `REQUEST_SOURCE_REVIEW` -> transitions status to `NEEDS_SOURCE_REVIEW`
   - `REQUEST_TAXONOMY_REVIEW` -> transitions status to `NEEDS_TAXONOMY_REVIEW`
5. **Rationale Requirement**: Corrections, rejections, and disputes require a non-empty `reviewer_rationale`.
6. **Immutable Audit Trail**: Every review decision writes an append-only row to `review_decisions` and `audit_logs`.
