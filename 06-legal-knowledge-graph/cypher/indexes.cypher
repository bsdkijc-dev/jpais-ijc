// JPAIS-IJC Neo4j Community Edition Property Indexes

CREATE INDEX idx_judgment_decision_date IF NOT EXISTS FOR (n:Judgment) ON (n.decision_date);
CREATE INDEX idx_judgment_case_number IF NOT EXISTS FOR (n:Judgment) ON (n.case_number);
CREATE INDEX idx_judgment_classification IF NOT EXISTS FOR (n:Judgment) ON (n.data_classification);
CREATE INDEX idx_provision_effective_from IF NOT EXISTS FOR (n:LegalProvision) ON (n.effective_from);
CREATE INDEX idx_provision_effective_until IF NOT EXISTS FOR (n:LegalProvision) ON (n.effective_until);
CREATE INDEX idx_provision_status IF NOT EXISTS FOR (n:LegalProvision) ON (n.legal_status);
CREATE INDEX idx_instrument_year IF NOT EXISTS FOR (n:LegalInstrument) ON (n.instrument_year);
CREATE INDEX idx_fact_category IF NOT EXISTS FOR (n:FactualProposition) ON (n.fact_category);
CREATE INDEX idx_evidence_status IF NOT EXISTS FOR (n:EvidenceItem) ON (n.evidentiary_status);
CREATE INDEX idx_passage_doc_id IF NOT EXISTS FOR (n:SourcePassage) ON (n.document_id);
CREATE INDEX idx_issue_label IF NOT EXISTS FOR (n:LegalIssue) ON (n.preferred_label);
CREATE INDEX idx_concept_label IF NOT EXISTS FOR (n:LegalConcept) ON (n.preferred_label);
