"""Compatibility adapter for Agent 003 (02-judgment-metadata)."""

from __future__ import annotations

from typing import Any, Dict

from src.graph_schema import DataClassification, GraphNode
from src.node_builder import build_node


def metadata_record_to_judgment_node(record: Dict[str, Any]) -> GraphNode:
    classification = DataClassification(record.get("data_classification", "S0"))
    props = {
        "judgment_id": record["judgment_id"],
        "source_identifier": record.get("source_identifier", record["judgment_id"]),
        "court_id": record["court_id"],
        "case_number": record["case_number"],
        "case_type": record.get("case_type", "UNKNOWN"),
        "decision_date": record["decision_date"],
        "jurisdiction": record.get("jurisdiction", "UNKNOWN"),
        "legal_domain": record.get("legal_domain", "UNKNOWN"),
        "metadata_version": record.get("metadata_version", "1.0.0"),
        "source_document_id": record["source_document_id"],
        "source_hash": record["source_hash"],
        "source_status": record.get("source_status", "APPROVED"),
        "provenance_reference": record.get("provenance_reference", record["source_document_id"]),
    }
    if record.get("synthetic_label"):
        props["synthetic_label"] = record["synthetic_label"]
    return build_node("Judgment", props, data_classification=classification)
