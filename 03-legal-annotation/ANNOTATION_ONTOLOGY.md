# Annotation Ontology (`ANNOTATION_ONTOLOGY.md`)

The canonical ontology uses a **Common Core + Domain Extension** architecture (`ontology/*.yaml`).

## A. Case Identification (from Agent 003 Verified Metadata)
`court`, `case_number`, `case_type`, `procedural_stage`, `judgment_date`, `document_id`, `judgment_id`, `jurisdiction_domain`.

## B. Procedural History
`INITIAL_FILING`, `PROCEDURAL_APPLICATION`, `PRELIMINARY_OBJECTION`, `FIRST_INSTANCE`, `APPEAL`, `CASSATION`, `JUDICIAL_REVIEW`, `PROCEDURAL_ORDER`, `PREVIOUS_DECISION`.

## C. Parties and Legal Positions
Roles: `CLAIMANT`, `DEFENDANT`, `PROSECUTOR`, `INTERVENING_PARTY`, `THIRD_PARTY`, `LEGAL_REPRESENTATIVE`.  
Positions: `LEGAL_POSITION`, `CLAIM`, `DEFENCE`, `OBJECTION`, `RELIEF_REQUEST`, `PROCEDURAL_ARGUMENT`.

## D. Facts
1. `ALLEGED_FACT`
2. `ADMITTED_FACT`
3. `DISPUTED_FACT`
4. `ESTABLISHED_FACT` (only when expressly determined by the court)
5. `BACKGROUND_FACT`
6. `PROCEDURAL_FACT`
7. `UNDETERMINED_FACT`

## E. Evidence
Categories: `DOCUMENTARY_EVIDENCE`, `WITNESS_TESTIMONY`, `EXPERT_TESTIMONY`, `PHYSICAL_EVIDENCE`, `ELECTRONIC_EVIDENCE`, `ADMISSION`, `CIRCUMSTANTIAL_EVIDENCE`, `OTHER_EVIDENCE`.  
Attributes: `evidence_description`, `proposing_party`, `judicial_treatment` (`ADMITTED`, `REJECTED`, `CONSIDERED`, `NOT_ASSESSED`), `evidentiary_relevance`, `source_passage`, `verification_status`.

## F. Legal Issues
Illustrative categories: `JURISDICTION`, `STANDING`, `ADMISSIBILITY`, `PROCEDURAL_LEGALITY`, `STATUTORY_INTERPRETATION`, `ELEMENTS_OF_OFFENCE`, `CONTRACT_FORMATION`, `BREACH_OF_OBLIGATION`, `CAUSATION`, `LIABILITY`, `DAMAGES`, `ADMINISTRATIVE_LEGALITY`, `RELIGIOUS_FAMILY_LAW`, `CONSTITUTIONAL_ISSUE`, `TAXATION`, `COMPETITION_COMMERCIAL`, `OTHER`.

## G. Legal Rules and Statutory Provisions
`legislation_name`, `article_or_section`, `paragraph_or_subsection`, `relevant_legal_rule`, `court_relied_upon` (boolean), `citation_role` (`APPLIED`, `MENTIONED_ONLY`, `DISTINGUISHED`), `source_passage`, `verification_status`.

## H. Judicial Reasoning
Analytical chain: `issue_considered` -> `applicable_legal_rule` -> `relevant_facts` -> `evidence_considered` -> `legal_interpretation` -> `application_of_law` -> `courts_reasoning` -> `intermediate_conclusion` -> `final_conclusion`.

## I. Judicial Considerations
`PROCEDURAL`, `SUBSTANTIVE_LEGAL`, `EVIDENTIARY`, `INTERPRETATIVE`, `PUBLIC_INTEREST`, `PROPORTIONALITY`, `INSTITUTIONAL`, `OTHER_EXPRESS`.

## J. Decision and Disposition
`decision_type`, `main_disposition`, `claims_outcome`, `conviction_or_acquittal`, `sentence_or_sanction`, `damages_or_remedies`, `costs`, `orders`, `separate_opinions`.

## K. Indonesian Judicial Domain Extensions
Supported domains: `GENERAL_CRIMINAL`, `GENERAL_CIVIL`, `RELIGIOUS_COURT`, `ADMINISTRATIVE_COURT`, `MILITARY_COURT`, `TAX_COURT`, `COMMERCIAL_COMPETITION`, `CONSTITUTIONAL_COURT`.
