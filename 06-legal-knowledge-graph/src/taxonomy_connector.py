"""Compatibility adapter for Agent 005 (04-legal-taxonomy)."""

from __future__ import annotations

from typing import Any, Dict

from src.graph_schema import DataClassification, GraphNode
from src.node_builder import build_node


def taxonomy_record_to_node(record: Dict[str, Any]) -> GraphNode:
    classification = DataClassification(record.get("data_classification", "S0"))
    props = {
        "taxonomy_concept_id": record["taxonomy_concept_id"],
        "preferred_label": record["preferred_label"],
        "indonesian_label": record.get("indonesian_label", ""),
        "domain_id": record.get("domain_id", ""),
        "taxonomy_version": record.get("taxonomy_version", "1.0.0"),
        "approval_status": record.get("approval_status", "PROPOSED"),
    }
    if record.get("synthetic_label"):
        props["synthetic_label"] = record["synthetic_label"]
    return build_node("TaxonomyConcept", props, data_classification=classification)
