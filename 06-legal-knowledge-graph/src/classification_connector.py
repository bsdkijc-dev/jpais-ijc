"""Compatibility adapter for Agent 006 (05-case-classification)."""

from __future__ import annotations

from typing import Any, Dict

from src.graph_schema import DataClassification, GraphNode, VerificationStatus
from src.node_builder import build_node


def classification_record_to_node(record: Dict[str, Any]) -> GraphNode:
    classification = DataClassification(record.get("data_classification", "S0"))
    origin = record.get("assertion_origin", "AI_SUGGESTED")
    status = record.get("verification_status", VerificationStatus.PENDING_HUMAN_REVIEW.value)
    if origin == "AI_SUGGESTED" and status == VerificationStatus.VERIFIED.value:
        raise ValueError("Agent 006 guardrail: AI classification cannot be marked VERIFIED.")
    props = {
        "classification_id": record["classification_id"],
        "judgment_id": record["judgment_id"],
        "legal_domain_id": record.get("legal_domain_id"),
        "case_type_id": record.get("case_type_id"),
        "taxonomy_concept_id": record.get("taxonomy_concept_id"),
        "assertion_origin": origin,
        "verification_status": status,
    }
    if record.get("synthetic_label"):
        props["synthetic_label"] = record["synthetic_label"]
    return build_node("Classification", props, data_classification=classification)
