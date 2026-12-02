// JPAIS-IJC Graph Validation Queries

// V1. AI-Suggested Relationships Incorrectly Marked Verified (BLOCKING)
MATCH ()-[r]->()
WHERE r.assertion_origin = 'AI_SUGGESTED' AND r.verification_status = 'VERIFIED'
RETURN r.relationship_id AS relationship_id, type(r) AS rel_type, r.source_document_id AS source_document_id;

// V2. Relationships Missing Provenance Hash or Source Document (BLOCKING)
MATCH ()-[r]->()
WHERE r.source_document_id IS NULL OR r.source_hash IS NULL
RETURN r.relationship_id AS relationship_id, type(r) AS rel_type;

// V3. Orphan Nodes (WARNING)
MATCH (n)
WHERE NOT (n)--()
RETURN labels(n) AS labels, properties(n) AS props;

// V4. Invalid Temporal Intervals on Provisions (BLOCKING)
MATCH (p:LegalProvision)
WHERE p.effective_from IS NOT NULL AND p.effective_until IS NOT NULL AND p.effective_from > p.effective_until
RETURN p.provision_id AS provision_id, p.effective_from AS effective_from, p.effective_until AS effective_until;
