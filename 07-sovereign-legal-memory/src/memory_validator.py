"""
Memory Quality, Integrity, and Maintenance Validator.
Checks duplicate summaries/IDs, SHA-256 hash integrity, broken taxonomy/graph references,
stale records, and synthetic-vs-public separation.
"""
from __future__ import annotations

import hashlib
from typing import Any, Dict, List

from src.memory_manager import MemoryManager


class MemoryValidator:
    def __init__(self, manager: MemoryManager) -> None:
        self.manager = manager

    def validate_all(self) -> Dict[str, Any]:
        records = self.manager.list_memory_records(include_synthetic=True)
        conn = self.manager.conn

        taxonomy_ids = {
            r["concept_id"]
            for r in conn.execute("SELECT concept_id FROM taxonomy_concepts").fetchall()
        }
        node_ids = {
            r["node_id"]
            for r in conn.execute("SELECT node_id FROM graph_nodes").fetchall()
        }

        hash_mismatches: List[str] = []
        broken_taxonomy_refs: List[str] = []
        broken_graph_refs: List[str] = []
        duplicate_summaries: List[List[str]] = []
        stale_records: List[str] = []
        missing_provenance: List[str] = []
        synthetic_isolation_violations: List[str] = []

        seen_summaries: Dict[str, str] = {}
        for rec in records:
            mid = rec["memory_id"]
            # Hash check for synthetic records using canonical formula
            expected_hash = hashlib.sha256(
                f"{rec['source_document_id']}|{rec['source_passage_id']}|{rec['summary']}".encode("utf-8")
            ).hexdigest()
            if rec["is_synthetic"] and rec["source_hash"] != expected_hash:
                hash_mismatches.append(mid)

            if rec.get("taxonomy_concept_id") and rec["taxonomy_concept_id"] not in taxonomy_ids:
                broken_taxonomy_refs.append(mid)

            if rec.get("graph_entity_id") and rec["graph_entity_id"] not in node_ids:
                broken_graph_refs.append(mid)

            norm_sum = rec["summary"].strip().lower()
            if norm_sum in seen_summaries:
                duplicate_summaries.append([seen_summaries[norm_sum], mid])
            else:
                seen_summaries[norm_sum] = mid

            if rec.get("valid_until") and rec["valid_until"] < "2026-01-01" and rec["memory_type"] == "LEGAL_PROVISION":
                stale_records.append(mid)

            if not rec.get("provenance"):
                missing_provenance.append(mid)

            if rec["is_synthetic"] and rec["source_status"] != "SYNTHETIC_DEMO":
                synthetic_isolation_violations.append(mid)

        # Graph edge integrity
        broken_edges: List[str] = []
        for edge in conn.execute("SELECT edge_id, source_node_id, target_node_id FROM graph_edges").fetchall():
            if edge["source_node_id"] not in node_ids or edge["target_node_id"] not in node_ids:
                broken_edges.append(edge["edge_id"])

        passed = (
            not hash_mismatches
            and not broken_taxonomy_refs
            and not broken_graph_refs
            and not duplicate_summaries
            and not missing_provenance
            and not synthetic_isolation_violations
            and not broken_edges
        )
        return {
            "passed": passed,
            "total_records": len(records),
            "hash_mismatches": hash_mismatches,
            "broken_taxonomy_refs": broken_taxonomy_refs,
            "broken_graph_refs": broken_graph_refs,
            "broken_edges": broken_edges,
            "duplicate_summaries": duplicate_summaries,
            "stale_provisions_historical": stale_records,
            "missing_provenance": missing_provenance,
            "synthetic_isolation_violations": synthetic_isolation_violations,
        }
