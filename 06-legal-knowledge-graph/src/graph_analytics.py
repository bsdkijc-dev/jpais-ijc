"""Descriptive Graph Analytics (zero external dependency fallback; optional NetworkX).

DISCLAIMER: Descriptive network metrics (degree, centrality, co-occurrence, components)
do not establish legal authority, binding precedent, or judicial correctness.
"""

from __future__ import annotations

from collections import Counter, defaultdict, deque
from typing import Any, Dict, List

from src.graph_manager import GraphBackend


def compute_graph_analytics(backend: GraphBackend) -> Dict[str, Any]:
    nodes = backend.get_all_nodes()
    rels = backend.get_all_relationships()

    node_counts_by_type = Counter(n.node_type for n in nodes)
    rel_counts_by_type = Counter(r.relationship_type for r in rels)

    # Adjacency for undirected connected components & degree
    adj: Dict[str, set] = {n.node_id: set() for n in nodes}
    in_deg: Counter = Counter()
    out_deg: Counter = Counter()

    for r in rels:
        if r.source_node_id in adj and r.target_node_id in adj:
            adj[r.source_node_id].add(r.target_node_id)
            adj[r.target_node_id].add(r.source_node_id)
        out_deg[r.source_node_id] += 1
        in_deg[r.target_node_id] += 1

    # Connected components (BFS)
    visited = set()
    components: List[int] = []
    for nid in adj:
        if nid not in visited:
            comp_size = 0
            q = deque([nid])
            visited.add(nid)
            while q:
                curr = q.popleft()
                comp_size += 1
                for nxt in adj[curr]:
                    if nxt not in visited:
                        visited.add(nxt)
                        q.append(nxt)
            components.append(comp_size)

    # Concept co-occurrence across judgments
    judgment_concepts: Dict[str, List[str]] = defaultdict(list)
    for r in rels:
        if r.relationship_type == "CONSIDERS_CONCEPT":
            judgment_concepts[r.source_node_id].append(r.target_node_id)

    co_occurrence: Counter = Counter()
    for concepts in judgment_concepts.values():
        unique_c = sorted(set(concepts))
        for i in range(len(unique_c)):
            for j in range(i + 1, len(unique_c)):
                co_occurrence[(unique_c[i], unique_c[j])] += 1

    # Citation network edges
    citations = [
        {"source": r.source_node_id, "target": r.target_node_id, "type": r.relationship_type}
        for r in rels
        if r.relationship_type in {"CITES_JUDGMENT", "REFERS_TO_JUDGMENT", "REVIEWS_DECISION", "OVERRULES_OR_DISTINGUISHES"}
    ]

    # Top degree nodes (descriptive only)
    total_nodes = max(1, len(nodes) - 1)
    degree_centrality = sorted(
        [
            {
                "node_id": n.node_id,
                "node_type": n.node_type,
                "degree": in_deg[n.node_id] + out_deg[n.node_id],
                "normalized_degree": round((in_deg[n.node_id] + out_deg[n.node_id]) / total_nodes, 4),
            }
            for n in nodes
        ],
        key=lambda x: x["degree"],
        reverse=True,
    )[:10]

    return {
        "disclaimer": "Descriptive network metrics only; centrality does not imply legal authority.",
        "node_counts_by_type": dict(node_counts_by_type),
        "relationship_counts_by_type": dict(rel_counts_by_type),
        "connected_components_count": len(components),
        "largest_component_size": max(components) if components else 0,
        "concept_co_occurrence": [
            {"concept_a": k[0], "concept_b": k[1], "shared_judgments": v}
            for k, v in co_occurrence.most_common(10)
        ],
        "citation_edges": citations,
        "top_degree_nodes": degree_centrality,
    }
