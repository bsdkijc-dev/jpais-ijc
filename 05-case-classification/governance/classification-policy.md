# Classification Policy (`05-case-classification`)

**Version:** 1.0.0  

## 1. Multi-Dimensional & Multi-Label Rules
- Every judgment may hold multiple classification records across the 8 independent dimensions:
  1. `legal_domain`
  2. `case_type`
  3. `legal_issue`
  4. `legal_principle`
  5. `procedural_stage`
  6. `evidence_type`
  7. `judicial_reasoning`
  8. `outcome_remedy`
- Multi-label classification is permitted whenever the source supports multiple concepts (e.g., multiple legal issues, multiple evidence categories, multiple reasoning patterns).
- Original source terminology (`original_source_label`) must be preserved alongside normalized taxonomy concepts (`taxonomy_concept_id`, `predicted_label`). Similar labels across court jurisdictions must not be assumed equivalent.

## 2. Epistemic Distinctions
- **Legal Principles (`legal_principle`)**: Strictly distinguish `EXPLICITLY_CITED`, `REASONING_DERIVED`, `ANNOTATOR_INTERPRETATION`, and `AI_CANDIDATE`. Never present an inferred principle as expressly cited by the court.
- **Evidence (`evidence_type`)**: Strictly distinguish `MENTIONED`, `SUBMITTED`, `ADMITTED`, `CHALLENGED`, `ASSESSED`, and `REJECTED_OR_LIMITED`. Mere mention of evidence does not establish judicial acceptance.
- **Outcome & Remedy (`outcome_remedy`)**: Never collapse acquittal (*bebas*), dismissal (*niet ontvankelijk verklaard* / NO), granting of claims (*dikabulkan*), annulment (*pembatalan*), and compensation (*ganti rugi*) into a single generic outcome.

## 3. Status Workflow
`UNCLASSIFIED` -> `CANDIDATE_GENERATED` -> `PENDING_HUMAN_REVIEW` -> `VERIFIED` / `VERIFIED_WITH_CORRECTIONS`

Exception / terminal states: `DISPUTED`, `REJECTED`, `INCOMPLETE`, `NEEDS_SOURCE_REVIEW`, `NEEDS_TAXONOMY_REVIEW`, `SUPERSEDED`, `WITHDRAWN`.
