"""Duplicate node/relationship detection and entity resolution safeguards.

Never silently merge two entities merely because their labels are similar.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, List

from src.graph_manager import GraphBackend


def detect_duplicates(backend: GraphBackend) -> Dict[str, List[Dict[str, Any]]]:
    nodes = backend.get_all_nodes()
    rels = backend.get_all_relationships()

    # 1. Potential Judgment duplicates by (court_id, case_number)
    by_case_key: Dict[tuple, List[str]] = defaultdict(list)
    # 2. Potential label collisions across distinct IDs (flagged for human review, never auto-merged)
    by_label_key: Dict[tuple, List[str]] = defaultdict(list)

    for n in nodes:
        if n.node_type == "Judgment":
            key = (n.properties.get("court_id"), n.properties.get("case_number"))
            if all(key):
                by_case_key[key].append(n.node_id)
        label = n.properties.get("preferred_label") or n.properties.get("court_name")
        if label:
            by_label_key[(n.node_type, str(label).strip().lower())].append(n.node_id)

    duplicate_judgments = [
        {"court_id": k[0], "case_number": k[1], "node_ids": ids}
        for k, ids in by_case_key.items()
        if len(ids) > 1
    ]
    similar_label_candidates = [
        {"node_type": k[0], "normalized_label": k[1], "node_ids": ids}
        for k, ids in by_label_key.items()
        if len(ids) > 1
    ]

    # 3. Structural duplicate relationships (same type, source, target, passage)
    rel_signatures: Dict[tuple, List[str]] = defaultdict(list)
    for r in rels:
        sig = (r.relationship_type, r.source_node_id, r.target_node_id, r.source_passage_id or "")
        rel_signatures[sig].append(r.relationship_id)

    duplicate_relationships = [
        {
            "relationship_type": k[0],
            "source_node_id": k[1],
            "target_node_id": k[2],
            "relationship_ids": ids,
        }
        for k, ids in rel_signatures.items()
        if len(ids) > 1
    ]

    return {
        "duplicate_judgments": duplicate_judgments,
        "similar_label_candidates": similar_label_candidates,
        "duplicate_relationships": duplicate_relationships,
    }
