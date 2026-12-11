# Legal Annotation Standard (`LEGAL_ANNOTATION_STANDARD.md`)

**Document ID:** `JPAIS-IJC-STD-004`  
**Alignment:** Designed to align with `00-governance-and-standards/LEGAL_ANNOTATION_STANDARD.md` (currently absent in environment; no conflicting rules introduced).

## 1. Purpose

Define mandatory rules for transforming judicial judgments into structured, source-grounded legal annotations.

## 2. Mandatory Distinctions

Every annotation record **must** assign an explicit semantic category from the controlled `annotation_type` vocabulary and preserve these boundaries:

| Category | Meaning | Prohibited Conflation |
|---|---|---|
| `PARTY_ALLEGATION` | Factual position asserted by a party | Never label as `COURT_FINDING` or `ESTABLISHED_FACT` |
| `EVIDENTIARY_MATERIAL` | Material presented or discussed as evidence | Never infer admission or judicial reliance without explicit text |
| `COURT_FINDING` | Factual conclusion expressly made by the court | Never infer from unchallenged party allegations |
| `LEGAL_RULE` | Statutory provision, regulation, or legal principle | Distinguish cited vs. applied rules (`court_relied_upon`) |
| `PARTY_SUBMISSION` | Legal argument or objection raised by a party | Never label as `JUDICIAL_REASONING` |
| `JUDICIAL_REASONING` | The court's own legal analysis and application | Never collapse with `DISPOSITION` or `PARTY_SUBMISSION` |
| `JUDICIAL_CONCLUSION` | The court's intermediate or final conclusion on an issue | Distinguish from operative `DISPOSITION` |
| `DISPOSITION` | Operative outcome, order, sentence, or remedy | Never infer finality or enforceability from text alone |
| `ANNOTATOR_INTERPRETATION` | Analytical interpretation by a human researcher | Must be explicitly tagged as analytical interpretation |
| `AI_SUGGESTED` (origin) | Machine-generated candidate annotation | Never auto-promoted to `VERIFIED` |

## 3. Prohibited Practices

- Collapsing categories into a generic `case_summary` field.
- Paraphrasing a passage and marking it as a verbatim judicial quotation.
- Fabricating page numbers, paragraph numbers, statutory articles, or precedent citations.
- Annotating documents that failed corpus eligibility or privacy screening.
