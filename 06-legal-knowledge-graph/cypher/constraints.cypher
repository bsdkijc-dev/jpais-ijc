// JPAIS-IJC Neo4j Community Edition Uniqueness Constraints
// Compatible with Neo4j 5.x

CREATE CONSTRAINT uniq_judgment_id IF NOT EXISTS FOR (n:Judgment) REQUIRE n.judgment_id IS UNIQUE;
CREATE CONSTRAINT uniq_court_id IF NOT EXISTS FOR (n:Court) REQUIRE n.court_id IS UNIQUE;
CREATE CONSTRAINT uniq_court_level_id IF NOT EXISTS FOR (n:CourtLevel) REQUIRE n.court_level_id IS UNIQUE;
CREATE CONSTRAINT uniq_jurisdiction_id IF NOT EXISTS FOR (n:Jurisdiction) REQUIRE n.jurisdiction_id IS UNIQUE;
CREATE CONSTRAINT uniq_legal_domain_id IF NOT EXISTS FOR (n:LegalDomain) REQUIRE n.domain_id IS UNIQUE;
CREATE CONSTRAINT uniq_case_type_id IF NOT EXISTS FOR (n:CaseType) REQUIRE n.case_type_id IS UNIQUE;
CREATE CONSTRAINT uniq_legal_issue_id IF NOT EXISTS FOR (n:LegalIssue) REQUIRE n.issue_id IS UNIQUE;
CREATE CONSTRAINT uniq_legal_concept_id IF NOT EXISTS FOR (n:LegalConcept) REQUIRE n.concept_id IS UNIQUE;
CREATE CONSTRAINT uniq_legal_principle_id IF NOT EXISTS FOR (n:LegalPrinciple) REQUIRE n.principle_id IS UNIQUE;
CREATE CONSTRAINT uniq_legal_doctrine_id IF NOT EXISTS FOR (n:LegalDoctrine) REQUIRE n.doctrine_id IS UNIQUE;
CREATE CONSTRAINT uniq_legal_provision_id IF NOT EXISTS FOR (n:LegalProvision) REQUIRE n.provision_id IS UNIQUE;
CREATE CONSTRAINT uniq_legal_instrument_id IF NOT EXISTS FOR (n:LegalInstrument) REQUIRE n.instrument_id IS UNIQUE;
CREATE CONSTRAINT uniq_party_role_id IF NOT EXISTS FOR (n:PartyRole) REQUIRE n.party_role_id IS UNIQUE;
CREATE CONSTRAINT uniq_factual_prop_id IF NOT EXISTS FOR (n:FactualProposition) REQUIRE n.fact_id IS UNIQUE;
CREATE CONSTRAINT uniq_evidence_item_id IF NOT EXISTS FOR (n:EvidenceItem) REQUIRE n.evidence_id IS UNIQUE;
CREATE CONSTRAINT uniq_annotation_id IF NOT EXISTS FOR (n:Annotation) REQUIRE n.annotation_id IS UNIQUE;
CREATE CONSTRAINT uniq_source_passage_id IF NOT EXISTS FOR (n:SourcePassage) REQUIRE n.passage_id IS UNIQUE;
CREATE CONSTRAINT uniq_judicial_reasoning_id IF NOT EXISTS FOR (n:JudicialReasoning) REQUIRE n.reasoning_id IS UNIQUE;
CREATE CONSTRAINT uniq_judicial_finding_id IF NOT EXISTS FOR (n:JudicialFinding) REQUIRE n.finding_id IS UNIQUE;
CREATE CONSTRAINT uniq_legal_argument_id IF NOT EXISTS FOR (n:LegalArgument) REQUIRE n.argument_id IS UNIQUE;
CREATE CONSTRAINT uniq_procedural_stage_id IF NOT EXISTS FOR (n:ProceduralStage) REQUIRE n.stage_id IS UNIQUE;
CREATE CONSTRAINT uniq_judicial_outcome_id IF NOT EXISTS FOR (n:JudicialOutcome) REQUIRE n.outcome_id IS UNIQUE;
CREATE CONSTRAINT uniq_remedy_id IF NOT EXISTS FOR (n:Remedy) REQUIRE n.remedy_id IS UNIQUE;
CREATE CONSTRAINT uniq_judge_ref_id IF NOT EXISTS FOR (n:JudgeReference) REQUIRE n.judge_ref_id IS UNIQUE;
CREATE CONSTRAINT uniq_legal_source_id IF NOT EXISTS FOR (n:LegalSource) REQUIRE n.legal_source_id IS UNIQUE;
CREATE CONSTRAINT uniq_taxonomy_concept_id IF NOT EXISTS FOR (n:TaxonomyConcept) REQUIRE n.taxonomy_concept_id IS UNIQUE;
CREATE CONSTRAINT uniq_classification_id IF NOT EXISTS FOR (n:Classification) REQUIRE n.classification_id IS UNIQUE;
