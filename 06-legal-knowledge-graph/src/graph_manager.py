"""Unified Graph Manager supporting SQLite (offline fallback) and Neo4j Community Edition."""

from __future__ import annotations

import json
import os
import sqlite3
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.graph_schema import GraphNode, GraphRelationship, utc_now_iso

DEFAULT_SQLITE_SCHEMA = Path(__file__).resolve().parent.parent / "database" / "sqlite" / "schema.sql"


class GraphBackend(ABC):
    @abstractmethod
    def initialise(self) -> None:
        ...

    @abstractmethod
    def upsert_node(self, node: GraphNode) -> bool:
        ...

    @abstractmethod
    def upsert_relationship(self, rel: GraphRelationship) -> bool:
        ...

    @abstractmethod
    def get_node(self, node_id: str) -> Optional[GraphNode]:
        ...

    @abstractmethod
    def get_all_nodes(self, node_type: Optional[str] = None) -> List[GraphNode]:
        ...

    @abstractmethod
    def get_all_relationships(self, relationship_type: Optional[str] = None) -> List[GraphRelationship]:
        ...

    @abstractmethod
    def record_batch(self, batch_record: Dict[str, Any]) -> None:
        ...

    @abstractmethod
    def get_batches(self) -> List[Dict[str, Any]]:
        ...

    @abstractmethod
    def close(self) -> None:
        ...


class SQLiteGraphBackend(GraphBackend):
    """Zero-dependency local SQLite graph store for offline development and CI testing."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self.db_path = str(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.initialise()

    def initialise(self) -> None:
        schema_sql = DEFAULT_SQLITE_SCHEMA.read_text(encoding="utf-8")
        self.conn.executescript(schema_sql)
        self.conn.commit()

    def upsert_node(self, node: GraphNode) -> bool:
        now = utc_now_iso()
        existing = self.get_node(node.node_id)
        props_json = json.dumps(node.properties, ensure_ascii=False, sort_keys=True)
        if existing is None:
            self.conn.execute(
                """
                INSERT INTO nodes (node_id, node_type, id_field, data_classification, properties_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    node.node_id,
                    node.node_type,
                    next(iter(node.properties.keys()), "node_id"),
                    node.data_classification.value,
                    props_json,
                    node.created_at or now,
                    now,
                ),
            )
            self.conn.commit()
            return True
        self.conn.execute(
            """
            UPDATE nodes
            SET node_type = ?, data_classification = ?, properties_json = ?, updated_at = ?
            WHERE node_id = ?
            """,
            (node.node_type, node.data_classification.value, props_json, now, node.node_id),
        )
        self.conn.commit()
        return False

    def upsert_relationship(self, rel: GraphRelationship) -> bool:
        cur = self.conn.execute(
            "SELECT relationship_id FROM relationships WHERE relationship_id = ?",
            (rel.relationship_id,),
        )
        exists = cur.fetchone() is not None
        props_json = json.dumps(rel.properties, ensure_ascii=False, sort_keys=True)
        if not exists:
            self.conn.execute(
                """
                INSERT INTO relationships (
                    relationship_id, relationship_type, source_node_id, target_node_id,
                    source_passage_id, source_document_id, source_hash, assertion_origin,
                    extraction_method, confidence_score, verification_status,
                    valid_from, valid_until, reviewer_reference, properties_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rel.relationship_id,
                    rel.relationship_type,
                    rel.source_node_id,
                    rel.target_node_id,
                    rel.source_passage_id,
                    rel.source_document_id,
                    rel.source_hash,
                    rel.assertion_origin.value,
                    rel.extraction_method,
                    rel.confidence_score,
                    rel.verification_status.value,
                    rel.valid_from,
                    rel.valid_until,
                    rel.reviewer_reference,
                    props_json,
                    rel.created_at,
                ),
            )
            self.conn.commit()
            return True
        self.conn.execute(
            """
            UPDATE relationships
            SET relationship_type = ?, source_node_id = ?, target_node_id = ?,
                source_passage_id = ?, source_document_id = ?, source_hash = ?,
                assertion_origin = ?, extraction_method = ?, confidence_score = ?,
                verification_status = ?, valid_from = ?, valid_until = ?,
                reviewer_reference = ?, properties_json = ?
            WHERE relationship_id = ?
            """,
            (
                rel.relationship_type,
                rel.source_node_id,
                rel.target_node_id,
                rel.source_passage_id,
                rel.source_document_id,
                rel.source_hash,
                rel.assertion_origin.value,
                rel.extraction_method,
                rel.confidence_score,
                rel.verification_status.value,
                rel.valid_from,
                rel.valid_until,
                rel.reviewer_reference,
                props_json,
                rel.relationship_id,
            ),
        )
        self.conn.commit()
        return False

    def get_node(self, node_id: str) -> Optional[GraphNode]:
        cur = self.conn.execute("SELECT * FROM nodes WHERE node_id = ?", (node_id,))
        row = cur.fetchone()
        if not row:
            return None
        return GraphNode(
            node_id=row["node_id"],
            node_type=row["node_type"],
            data_classification=row["data_classification"],
            properties=json.loads(row["properties_json"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def get_all_nodes(self, node_type: Optional[str] = None) -> List[GraphNode]:
        if node_type:
            cur = self.conn.execute("SELECT * FROM nodes WHERE node_type = ? ORDER BY node_id", (node_type,))
        else:
            cur = self.conn.execute("SELECT * FROM nodes ORDER BY node_type, node_id")
        return [
            GraphNode(
                node_id=r["node_id"],
                node_type=r["node_type"],
                data_classification=r["data_classification"],
                properties=json.loads(r["properties_json"]),
                created_at=r["created_at"],
                updated_at=r["updated_at"],
            )
            for r in cur.fetchall()
        ]

    def get_all_relationships(self, relationship_type: Optional[str] = None) -> List[GraphRelationship]:
        if relationship_type:
            cur = self.conn.execute(
                "SELECT * FROM relationships WHERE relationship_type = ? ORDER BY relationship_id",
                (relationship_type,),
            )
        else:
            cur = self.conn.execute("SELECT * FROM relationships ORDER BY relationship_id")
        return [
            GraphRelationship(
                relationship_id=r["relationship_id"],
                relationship_type=r["relationship_type"],
                source_node_id=r["source_node_id"],
                target_node_id=r["target_node_id"],
                source_passage_id=r["source_passage_id"],
                source_document_id=r["source_document_id"],
                source_hash=r["source_hash"],
                assertion_origin=r["assertion_origin"],
                extraction_method=r["extraction_method"],
                confidence_score=r["confidence_score"],
                verification_status=r["verification_status"],
                valid_from=r["valid_from"],
                valid_until=r["valid_until"],
                reviewer_reference=r["reviewer_reference"],
                properties=json.loads(r["properties_json"]),
                created_at=r["created_at"],
            )
            for r in cur.fetchall()
        ]

    def record_batch(self, batch_record: Dict[str, Any]) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO ingestion_batches (
                batch_id, manifest_id, input_hash, dry_run, total_records,
                accepted_records, rejected_records, errors_json, software_version, processed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                batch_record["batch_id"],
                batch_record.get("manifest_id"),
                batch_record["input_hash"],
                1 if batch_record.get("dry_run", True) else 0,
                batch_record.get("total_records", 0),
                batch_record.get("accepted_records", 0),
                batch_record.get("rejected_records", 0),
                json.dumps(batch_record.get("errors", [])),
                batch_record.get("software_version", "1.0.0"),
                batch_record["processed_at"],
            ),
        )
        self.conn.commit()

    def get_batches(self) -> List[Dict[str, Any]]:
        cur = self.conn.execute("SELECT * FROM ingestion_batches ORDER BY processed_at DESC")
        rows = []
        for r in cur.fetchall():
            rows.append(
                {
                    "batch_id": r["batch_id"],
                    "manifest_id": r["manifest_id"],
                    "input_hash": r["input_hash"],
                    "dry_run": bool(r["dry_run"]),
                    "total_records": r["total_records"],
                    "accepted_records": r["accepted_records"],
                    "rejected_records": r["rejected_records"],
                    "errors": json.loads(r["errors_json"]),
                    "software_version": r["software_version"],
                    "processed_at": r["processed_at"],
                }
            )
        return rows

    def close(self) -> None:
        self.conn.close()


class Neo4jGraphBackend(GraphBackend):
    """Neo4j Community Edition backend using environment-variable credentials only."""

    def __init__(
        self,
        uri: Optional[str] = None,
        user: Optional[str] = None,
        password: Optional[str] = None,
    ) -> None:
        try:
            from neo4j import GraphDatabase  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                "The 'neo4j' Python driver is not installed. Install it or use SQLiteGraphBackend."
            ) from exc

        resolved_uri = uri or os.environ.get("NEO4J_URI", "bolt://127.0.0.1:7687")
        resolved_user = user or os.environ.get("NEO4J_USER", "neo4j")
        resolved_password = password or os.environ.get("NEO4J_PASSWORD")
        if not resolved_password:
            raise RuntimeError("NEO4J_PASSWORD environment variable is required (no hardcoded credentials allowed).")
        self.driver = GraphDatabase.driver(resolved_uri, auth=(resolved_user, resolved_password))

    def initialise(self) -> None:
        cypher_dir = Path(__file__).resolve().parent.parent / "cypher"
        for script_name in ["constraints.cypher", "indexes.cypher"]:
            statements = [
                stmt.strip()
                for stmt in (cypher_dir / script_name).read_text(encoding="utf-8").split(";")
                if stmt.strip() and not stmt.strip().startswith("//")
            ]
            with self.driver.session() as session:
                for stmt in statements:
                    session.run(stmt)

    def upsert_node(self, node: GraphNode) -> bool:
        props = dict(node.properties)
        props["node_id"] = node.node_id
        props["data_classification"] = node.data_classification.value
        props["updated_at"] = utc_now_iso()
        query = f"MERGE (n:{node.node_type} {{node_id: $node_id}}) SET n += $props RETURN n"
        with self.driver.session() as session:
            session.run(query, node_id=node.node_id, props=props)
        return True

    def upsert_relationship(self, rel: GraphRelationship) -> bool:
        props = dict(rel.properties)
        props.update(
            {
                "relationship_id": rel.relationship_id,
                "source_passage_id": rel.source_passage_id,
                "source_document_id": rel.source_document_id,
                "source_hash": rel.source_hash,
                "assertion_origin": rel.assertion_origin.value,
                "extraction_method": rel.extraction_method,
                "confidence_score": rel.confidence_score,
                "verification_status": rel.verification_status.value,
                "valid_from": rel.valid_from,
                "valid_until": rel.valid_until,
                "reviewer_reference": rel.reviewer_reference,
                "created_at": rel.created_at,
            }
        )
        query = (
            f"MATCH (a {{node_id: $src}}), (b {{node_id: $dst}}) "
            f"MERGE (a)-[r:{rel.relationship_type} {{relationship_id: $rel_id}}]->(b) "
            f"SET r += $props RETURN r"
        )
        with self.driver.session() as session:
            session.run(query, src=rel.source_node_id, dst=rel.target_node_id, rel_id=rel.relationship_id, props=props)
        return True

    def get_node(self, node_id: str) -> Optional[GraphNode]:
        with self.driver.session() as session:
            rec = session.run("MATCH (n {node_id: $node_id}) RETURN labels(n) AS lbls, properties(n) AS props", node_id=node_id).single()
            if not rec:
                return None
            props = dict(rec["props"])
            lbl = rec["lbls"][0]
            return GraphNode(
                node_id=node_id,
                node_type=lbl,
                data_classification=props.get("data_classification", "S0"),
                properties=props,
            )

    def get_all_nodes(self, node_type: Optional[str] = None) -> List[GraphNode]:
        cypher = f"MATCH (n:{node_type}) RETURN labels(n) AS lbls, properties(n) AS props" if node_type else "MATCH (n) RETURN labels(n) AS lbls, properties(n) AS props"
        with self.driver.session() as session:
            return [
                GraphNode(
                    node_id=r["props"]["node_id"],
                    node_type=r["lbls"][0],
                    data_classification=r["props"].get("data_classification", "S0"),
                    properties=dict(r["props"]),
                )
                for r in session.run(cypher)
            ]

    def get_all_relationships(self, relationship_type: Optional[str] = None) -> List[GraphRelationship]:
        rel_clause = f"[r:{relationship_type}]" if relationship_type else "[r]"
        cypher = f"MATCH (a)-{rel_clause}->(b) RETURN a.node_id AS src, b.node_id AS dst, type(r) AS rtype, properties(r) AS props"
        with self.driver.session() as session:
            results = []
            for r in session.run(cypher):
                p = dict(r["props"])
                results.append(
                    GraphRelationship(
                        relationship_id=p["relationship_id"],
                        relationship_type=r["rtype"],
                        source_node_id=r["src"],
                        target_node_id=r["dst"],
                        source_passage_id=p.get("source_passage_id"),
                        source_document_id=p["source_document_id"],
                        source_hash=p["source_hash"],
                        assertion_origin=p["assertion_origin"],
                        extraction_method=p["extraction_method"],
                        confidence_score=p["confidence_score"],
                        verification_status=p["verification_status"],
                        valid_from=p.get("valid_from"),
                        valid_until=p.get("valid_until"),
                        reviewer_reference=p.get("reviewer_reference"),
                    )
                )
            return results

    def record_batch(self, batch_record: Dict[str, Any]) -> None:
        with self.driver.session() as session:
            session.run(
                "MERGE (b:IngestionBatch {batch_id: $batch_id}) SET b += $props",
                batch_id=batch_record["batch_id"],
                props=batch_record,
            )

    def get_batches(self) -> List[Dict[str, Any]]:
        with self.driver.session() as session:
            return [dict(r["props"]) for r in session.run("MATCH (b:IngestionBatch) RETURN properties(b) AS props")]

    def close(self) -> None:
        self.driver.close()


def create_graph_backend(
    backend_type: Optional[str] = None,
    sqlite_path: str | Path = "database/sqlite/jpais_graph.db",
) -> GraphBackend:
    selected = (backend_type or os.environ.get("JPAIS_GRAPH_BACKEND", "sqlite")).lower()
    if selected == "neo4j":
        return Neo4jGraphBackend()
    return SQLiteGraphBackend(sqlite_path)
