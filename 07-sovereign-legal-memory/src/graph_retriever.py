"""
Graph Memory & Multi-Hop Retrieval Connector.
Uses the local SQLite graph tables in MVP mode and exposes a Neo4j Bolt adapter status check.
Records full traversal paths and provenance on every hop.
"""
from __future__ import annotations

from collections import deque
from typing import Any, Dict, List, Optional, Set, Tuple

from src.memory_manager import MemoryManager

VALID_RELATIONSHIP_TYPES = {
    "ADDRESSES_ISSUE",
    "CITES_PROVISION",
    "CONNECTED_TO",
    "INTERPRETED_BY",
    "CONTAINS_REASONING",
    "SUPPORTED_BY_EVIDENCE",
    "GROUNDED_IN",
    "RELATES_TO_CONCEPT",
    "SUPERSEDES",
    "AMENDS",
    "REPEALS",
    "CITES_JUDGMENT",
}


class GraphRetriever:
    def __init__(self, manager: MemoryManager) -> None:
        self.manager = manager

    def multi_hop_traverse(
        self,
        start_node_id: str,
        max_hops: int = 2,
        allowed_relationships: Optional[Set[str]] = None,
    ) -> Dict[str, Any]:
        conn = self.manager.conn
        start_node = conn.execute("SELECT * FROM graph_nodes WHERE node_id = ?", (start_node_id,)).fetchone()
        if not start_node:
            return {"start_node_id": start_node_id, "paths": [], "reached_memory_ids": [], "limitations": ["Start node not found in graph."]}

        queue: deque[Tuple[str, List[Dict[str, Any]]]] = deque([(start_node_id, [])])
        visited: Set[str] = {start_node_id}
        paths: List[Dict[str, Any]] = []
        reached_memory_ids: List[str] = []
        if start_node["memory_id"]:
            reached_memory_ids.append(start_node["memory_id"])

        while queue:
            curr_id, curr_hops = queue.popleft()
            if len(curr_hops) >= max_hops:
                continue

            edges = conn.execute(
                """
                SELECT e.*, n.node_type AS target_type, n.label AS target_label, n.memory_id AS target_memory_id
                FROM graph_edges e
                JOIN graph_nodes n ON n.node_id = e.target_node_id
                WHERE e.source_node_id = ?
                UNION ALL
                SELECT e.*, n.node_type AS target_type, n.label AS target_label, n.memory_id AS target_memory_id
                FROM graph_edges e
                JOIN graph_nodes n ON n.node_id = e.source_node_id
                WHERE e.target_node_id = ?
                """,
                (curr_id, curr_id),
            ).fetchall()

            for edge in edges:
                rel = edge["relationship_type"]
                if rel not in VALID_RELATIONSHIP_TYPES:
                    continue
                if allowed_relationships and rel not in allowed_relationships:
                    continue

                next_id = edge["target_node_id"] if edge["source_node_id"] == curr_id else edge["source_node_id"]
                if next_id in visited:
                    continue
                visited.add(next_id)

                hop_entry = {
                    "source": curr_id,
                    "relationship": rel,
                    "target": next_id,
                    "source_passage_id": edge["source_passage_id"],
                    "verification_status": edge["verification_status"],
                }
                new_hops = curr_hops + [hop_entry]
                if edge["target_memory_id"] and edge["target_memory_id"] not in reached_memory_ids:
                    reached_memory_ids.append(edge["target_memory_id"])

                statuses = {h["verification_status"] for h in new_hops}
                path_ver = "VERIFIED" if statuses == {"VERIFIED"} else (
                    "VERIFIED_WITH_CORRECTIONS" if statuses <= {"VERIFIED", "VERIFIED_WITH_CORRECTIONS"} else "PENDING_HUMAN_REVIEW"
                )
                paths.append(
                    {
                        "start_entity_id": start_node_id,
                        "end_entity_id": next_id,
                        "hops": new_hops,
                        "supporting_source_refs": [h["source_passage_id"] for h in new_hops if h.get("source_passage_id")],
                        "retrieval_method": "LOCAL_GRAPH_BFS",
                        "verification_status": path_ver,
                        "limitations": [],
                    }
                )
                queue.append((next_id, new_hops))

        return {
            "start_node_id": start_node_id,
            "paths": paths,
            "reached_memory_ids": reached_memory_ids,
            "limitations": [] if paths else ["No connected graph paths found within hop budget."],
        }

    def expand_from_memory_ids(self, seed_memory_ids: List[str], max_hops: int = 2) -> Dict[str, Any]:
        conn = self.manager.conn
        all_paths: List[Dict[str, Any]] = []
        expanded_records: Dict[str, Dict[str, Any]] = {}

        for mid in seed_memory_ids:
            node_row = conn.execute("SELECT node_id FROM graph_nodes WHERE memory_id = ?", (mid,)).fetchone()
            if not node_row:
                continue
            res = self.multi_hop_traverse(node_row["node_id"], max_hops=max_hops)
            all_paths.extend(res["paths"])
            for target_mid in res["reached_memory_ids"]:
                if target_mid not in expanded_records:
                    rec = self.manager.get_memory_record(target_mid)
                    if rec and rec["verification_status"] != "REJECTED":
                        rec["graph_score"] = 1.0 if target_mid in seed_memory_ids else 0.75
                        rec["retrieval_channel"] = "GRAPH_MULTI_HOP"
                        expanded_records[target_mid] = rec

        return {
            "paths": all_paths,
            "candidates": list(expanded_records.values()),
        }

    @staticmethod
    def neo4j_adapter_status() -> Dict[str, Any]:
        try:
            __import__("neo4j")
            return {"available": True, "backend": "neo4j_bolt"}
        except ImportError:
            return {
                "available": False,
                "backend": "neo4j_bolt",
                "status": "NOT_INSTALLED",
                "fallback": "local_sqlite_graph",
            }
