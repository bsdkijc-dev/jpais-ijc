"""
Query Decomposer: breaks a parsed legal query into channel-specific sub-queries.
"""
from __future__ import annotations

from typing import Any, Dict


def decompose_query(normalized: Dict[str, Any], parsed: Dict[str, Any], intent: str) -> Dict[str, Any]:
    return {
        "lexical_query": normalized["normalized_query"],
        "semantic_query": normalized["raw_query"],
        "metadata_filters": {
            "legal_domain": parsed.get("legal_domain"),
            "court_id": parsed.get("court_id"),
        },
        "temporal_anchor": parsed.get("target_date"),
        "provision_refs": parsed.get("provisions", []),
        "enable_graph_expansion": True,
        "max_graph_hops": 3 if intent in {"GRAPH_RELATION", "COMPARE_JUDGMENTS", "PRINCIPLE_EVOLUTION"} else 2,
    }
