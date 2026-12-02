"""Knowledge graph structural, referential, provenance, and temporal integrity metrics."""

from __future__ import annotations

from typing import Any


def compute_graph_metrics(nodes: list[dict[str, Any]], edges: list[dict[str, Any]]) -> dict[str, float]:
    node_ids = [n.get("node_id") for n in nodes if n.get("node_id")]
    unique_node_ids = set(node_ids)
    total_nodes = len(nodes)
    duplicate_nodes = max(0, len(node_ids) - len(unique_node_ids))
    valid_nodes = sum(1 for n in nodes if n.get("node_id") and n.get("node_type"))

    connected_nodes: set[str] = set()
    valid_edges = 0
    invalid_edges = 0
    provenance_items = 0

    for n in nodes:
        if n.get("provenance_source"):
            provenance_items += 1

    for e in edges:
        src = e.get("source_id")
        dst = e.get("target_id")
        rel = e.get("relation_type")
        has_prov = bool(e.get("provenance_source"))
        if has_prov:
            provenance_items += 1
        temporal_ok = True
        if e.get("source_date") and e.get("target_date") and rel == "CITES":
            # A ruling cannot cite a future ruling
            if str(e["source_date"]) < str(e["target_date"]):
                temporal_ok = False
        if src in unique_node_ids and dst in unique_node_ids and rel and temporal_ok:
            valid_edges += 1
            connected_nodes.add(src)
            connected_nodes.add(dst)
        else:
            invalid_edges += 1

    orphan_nodes = len(unique_node_ids - connected_nodes)
    total_items = total_nodes + len(edges)

    return {
        "node_integrity_rate": round(valid_nodes / total_nodes, 4) if total_nodes else 1.0,
        "relationship_integrity_rate": round(valid_edges / len(edges), 4) if edges else 1.0,
        "provenance_coverage": round(provenance_items / total_items, 4) if total_items else 1.0,
        "orphan_node_rate": round(orphan_nodes / len(unique_node_ids), 4) if unique_node_ids else 0.0,
        "duplicate_node_rate": round(duplicate_nodes / total_nodes, 4) if total_nodes else 0.0,
        "invalid_edge_rate": round(invalid_edges / len(edges), 4) if edges else 0.0,
    }
