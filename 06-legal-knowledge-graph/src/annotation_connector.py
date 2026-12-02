"""Compatibility adapter for Agent 004 (03-legal-annotation)."""

from __future__ import annotations

from typing import Any, Dict

from src.graph_schema import DataClassification, GraphNode, VerificationStatus
from src.node_builder import build_node


def annotation_record_to_node(record: Dict[str, Any]) -> GraphNode:
    classification = DataClassification(record.get("data_classification", "S0"))
    origin = record.get("assertion_origin", "AI_SUGGESTED")
    status = record.get("verification_status", VerificationStatus.PENDING_HUMAN_REVIEW.value)
    if origin == "AI_SUGGESTED" and status == VerificationStatus.VERIFIED.value:
        raise ValueError("Agent 004 guardrail: AI_SUGGESTED annotation cannot enter as VERIFIED.")
    props = {
        "annotation_id": record["annotation_id"],
        "judgment_id": record["judgment_id"],
        "annotation_type": record.get("annotation_type", "LEGAL_NOTE"),
        "source_passage_id": record.get("source_passage_id"),
        "assertion_origin": origin,
        "verification_status": status,
    }
    if record.get("synthetic_label"):
        props["synthetic_label"] = record["synthetic_label"]
    return build_node("Annotation", props, data_classification=classification)
