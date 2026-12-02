# Human Review & Approval Policy

## 1. Mandatory Human-in-the-Loop
Automated metrics, entailment checks, and privacy scanners are preliminary decision-support tools. Authorised human reviewers are required for:
- Adjudicating inter-annotator disagreements (`adjudication_records`).
- Promoting any dataset to `VERIFIED`, `APPROVED_FOR_INTERNAL_USE`, or `APPROVED_FOR_PUBLIC_RELEASE`.
- Resolving privacy flags (`privacy_assessments`).
- Approving benchmark releases (`release_records`).

## 2. Explicit Lifecycle Statuses
Allowed statuses across runs, datasets, and approvals:
`DRAFT`, `PROPOSED`, `UNDER_REVIEW`, `NEEDS_CORRECTION`, `VERIFIED`, `APPROVED_FOR_INTERNAL_USE`, `APPROVED_FOR_PUBLIC_RELEASE`, `REJECTED`, `SUPERSEDED`, `WITHDRAWN`.

## 3. Reviewer Privacy
Reviewer identities in `reviewer_assignments`, `reviewer_decisions`, and `human_approvals` are recorded using approved internal or pseudonymous reviewer IDs (e.g., `REV-001`) without exposing unnecessary personal data.
