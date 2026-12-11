# Annotation Label Dictionary (`ANNOTATION_LABEL_DICTIONARY.md`)

## 1. `annotation_type`
- `CASE_IDENTIFICATION` — Verified case metadata anchor
- `PROCEDURAL_HISTORY` — Filing, appeals, orders, prior decisions
- `PARTY_POSITION` — Party role, claims, defences, relief requests
- `PARTY_ALLEGATION` — Factual assertion by a party
- `PARTY_SUBMISSION` — Legal argument by a party
- `FACT_ANNOTATION` — Categorized fact (alleged, admitted, disputed, established, background, procedural, undetermined)
- `COURT_FINDING` — Express factual finding by the court
- `EVIDENTIARY_MATERIAL` — Evidence item and its judicial treatment
- `LEGAL_ISSUE` — Distinct legal question before the court
- `LEGAL_RULE` — Statutory provision, regulation, or legal principle
- `PRECEDENT_REFERENCE` — Cited prior judicial decision
- `JUDICIAL_REASONING` — Court's analytical reasoning chain
- `JUDICIAL_CONSIDERATION` — Expressly stated procedural/substantive/public-interest consideration
- `JUDICIAL_CONCLUSION` — Court's intermediate or final conclusion on an issue
- `DISPOSITION` — Operative order, outcome, sentence, remedy, costs
- `ANNOTATOR_INTERPRETATION` — Explicit researcher analytical note

## 2. `origin`
- `HUMAN_CREATED`
- `RULE_BASED_EXTRACTED`
- `AI_SUGGESTED`
- `HUMAN_CORRECTED`
- `HUMAN_VERIFIED`

## 3. `review_status`
- `DRAFT`
- `PENDING_HUMAN_REVIEW`
- `VERIFIED`
- `VERIFIED_WITH_CORRECTIONS`
- `DISPUTED`
- `REJECTED`
- `INCOMPLETE`
- `WITHDRAWN`

## 4. `confidence_level`
- `STRONG` (`0.95–1.00`)
- `HIGH` (`0.80–0.94`)
- `MODERATE` (`0.60–0.79`)
- `WEAK` (`0.30–0.59`)
- `VERY_WEAK` (`0.00–0.29`)
