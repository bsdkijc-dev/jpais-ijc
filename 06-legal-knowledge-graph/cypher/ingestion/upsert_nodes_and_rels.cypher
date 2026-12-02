// Idempotent Cypher Ingestion Templates (Parameterized)

// 1. Upsert Judgment Node
MERGE (j:Judgment {judgment_id: $judgment_id})
SET j += $properties;

// 2. Upsert Typed Relationship with Provenance (Example: CITES_PROVISION)
MATCH (j:Judgment {judgment_id: $source_node_id})
MATCH (p:LegalProvision {provision_id: $target_node_id})
MERGE (j)-[r:CITES_PROVISION {relationship_id: $relationship_id}]->(p)
SET r += $rel_properties;
