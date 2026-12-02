// JPAIS-IJC Descriptive Graph Analytics Queries
// NOTE: Network metrics are descriptive only and do not establish legal authority or judicial correctness.

// A1. Concept Co-Occurrence Across Judgments
MATCH (c1:LegalConcept)<-[:CONSIDERS_CONCEPT]-(j:Judgment)-[:CONSIDERS_CONCEPT]->(c2:LegalConcept)
WHERE c1.concept_id < c2.concept_id
RETURN c1.preferred_label AS concept_a, c2.preferred_label AS concept_b, count(DISTINCT j) AS shared_judgments
ORDER BY shared_judgments DESC;

// A2. Provision Citation Degree
MATCH (j:Judgment)-[:CITES_PROVISION]->(p:LegalProvision)
RETURN p.provision_id AS provision_id, p.article_number AS article_number, count(DISTINCT j) AS citing_judgments
ORDER BY citing_judgments DESC;

// A3. Court & Legal Domain Distribution
MATCH (j:Judgment)-[:DECIDED_BY]->(c:Court)
OPTIONAL MATCH (j)-[:BELONGS_TO_DOMAIN]->(d:LegalDomain)
RETURN c.court_name AS court_name, d.label AS legal_domain, count(DISTINCT j) AS judgment_count
ORDER BY judgment_count DESC;
