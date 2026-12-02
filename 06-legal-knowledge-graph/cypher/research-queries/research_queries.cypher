// JPAIS-IJC Required Cypher Research Query Library (Queries 1–15)
// All queries use exact schema labels and property names.

// Q1. Find all judgments addressing a legal issue
MATCH (j:Judgment)-[:ADDRESSES_ISSUE]->(i:LegalIssue {issue_id: $issue_id})
RETURN j.judgment_id AS judgment_id, j.case_number AS case_number, j.decision_date AS decision_date, i.preferred_label AS issue_label;

// Q2. Find judgments citing a statutory provision
MATCH (j:Judgment)-[r:CITES_PROVISION]->(p:LegalProvision {provision_id: $provision_id})
RETURN j.judgment_id AS judgment_id, j.case_number AS case_number, r.verification_status AS verification_status, r.source_passage_id AS source_passage_id;

// Q3. Find provisions cited by a particular judgment
MATCH (j:Judgment {judgment_id: $judgment_id})-[r:CITES_PROVISION]->(p:LegalProvision)
OPTIONAL MATCH (p)-[:PUBLISHED_IN]->(inst:LegalInstrument)
RETURN p.provision_id AS provision_id, p.article_number AS article_number, inst.official_title AS instrument_title, r.verification_status AS verification_status;

// Q4. Find judgments belonging to a legal domain
MATCH (j:Judgment)-[:BELONGS_TO_DOMAIN]->(d:LegalDomain {domain_id: $domain_id})
RETURN j.judgment_id AS judgment_id, j.case_number AS case_number, j.decision_date AS decision_date, d.label AS domain_label;

// Q5. Find legal issues related to a concept
MATCH (j:Judgment)-[:ADDRESSES_ISSUE]->(i:LegalIssue)
MATCH (j)-[:CONSIDERS_CONCEPT]->(c:LegalConcept {concept_id: $concept_id})
RETURN DISTINCT i.issue_id AS issue_id, i.preferred_label AS issue_label, c.preferred_label AS concept_label;

// Q6. Find relationships between judgments
MATCH (j1:Judgment)-[r:CITES_JUDGMENT|REFERS_TO_JUDGMENT|REVIEWS_DECISION|OVERRULES_OR_DISTINGUISHES]->(j2:Judgment)
RETURN j1.judgment_id AS source_judgment, type(r) AS relationship_type, j2.judgment_id AS target_judgment, r.verification_status AS verification_status;

// Q7. Find judgments discussing a particular evidence category
MATCH (j:Judgment)-[:DISCUSSES_EVIDENCE]->(e:EvidenceItem {evidence_type: $evidence_type})
RETURN j.judgment_id AS judgment_id, e.evidence_id AS evidence_id, e.evidentiary_status AS evidentiary_status, e.court_assessment AS court_assessment;

// Q8. Find judicial reasoning associated with a legal principle
MATCH (jr:JudicialReasoning)-[r:APPLIES]->(lp:LegalPrinciple {principle_id: $principle_id})
OPTIONAL MATCH (j:Judgment)-[:CONTAINS_REASONING]->(jr)
RETURN j.judgment_id AS judgment_id, jr.reasoning_id AS reasoning_id, jr.reasoning_text AS reasoning_text, lp.preferred_label AS principle_label;

// Q9. Find the source passages supporting a graph assertion
MATCH ()-[r {relationship_id: $relationship_id}]->()
OPTIONAL MATCH (sp:SourcePassage {passage_id: r.source_passage_id})
RETURN r.relationship_id AS relationship_id, type(r) AS rel_type, r.source_document_id AS source_document_id, sp.passage_id AS passage_id, sp.section_name AS section_name, sp.text_hash AS text_hash;

// Q10. Find unverified relationships
MATCH (a)-[r]->(b)
WHERE r.verification_status IN ['UNVERIFIED', 'PENDING_HUMAN_REVIEW']
RETURN r.relationship_id AS relationship_id, type(r) AS rel_type, r.assertion_origin AS assertion_origin, r.verification_status AS verification_status, labels(a) AS from_labels, labels(b) AS to_labels;

// Q11. Find concepts with missing provenance
MATCH (c:LegalConcept)
WHERE c.source_reference IS NULL AND NOT (:Judgment)-[:CONSIDERS_CONCEPT]->(c)
RETURN c.concept_id AS concept_id, c.preferred_label AS preferred_label;

// Q12. Find legal provisions with historical validity (applicable at a given date)
MATCH (p:LegalProvision)
WHERE p.effective_from <= $target_date AND (p.effective_until IS NULL OR p.effective_until >= $target_date)
RETURN p.provision_id AS provision_id, p.instrument_id AS instrument_id, p.article_number AS article_number, p.effective_from AS effective_from, p.effective_until AS effective_until, p.legal_status AS legal_status;

// Q13. Find potential citation networks
MATCH path = (j1:Judgment)-[:CITES_JUDGMENT*1..3]->(j2:Judgment)
RETURN j1.judgment_id AS origin_judgment, j2.judgment_id AS cited_judgment, length(path) AS hop_distance;

// Q14. Find taxonomy concepts with no judgment connections
MATCH (tc:TaxonomyConcept)
WHERE NOT (:Judgment)-[:ADDRESSES_ISSUE]->(:LegalIssue)-[:USES_CONCEPT]->(tc)
  AND NOT (:Judgment)-[:HAS_CLASSIFICATION]->(:Classification)-[:USES_CONCEPT]->(tc)
RETURN tc.taxonomy_concept_id AS taxonomy_concept_id, tc.preferred_label AS preferred_label;

// Q15. Find duplicate or conflicting graph entities (same preferred_label or case_number across distinct IDs)
MATCH (n:Judgment), (m:Judgment)
WHERE n.judgment_id < m.judgment_id AND n.case_number = m.case_number AND n.court_id = m.court_id
RETURN n.judgment_id AS id_a, m.judgment_id AS id_b, n.case_number AS duplicate_case_number;
