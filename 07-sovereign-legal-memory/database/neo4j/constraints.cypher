// Neo4j Constraints for Agent 007 Integration (Optional Scale-Up)
CREATE CONSTRAINT jpais_node_id IF NOT EXISTS FOR (n:LegalEntity) REQUIRE n.node_id IS UNIQUE;
CREATE CONSTRAINT jpais_judgment_id IF NOT EXISTS FOR (j:Judgment) REQUIRE j.source_judgment_id IS UNIQUE;
CREATE CONSTRAINT jpais_provision_id IF NOT EXISTS FOR (p:LegalProvision) REQUIRE p.provision_id IS UNIQUE;
