"""Typed relationship construction with mandatory provenance enforcement."""

from __future__ import annotations

import hashlib
from typing import Any, Dict, Optional

from src.graph_schema import (
    ALLOWED_RELATIONSHIP_TYPES,
    AssertionOrigin,
    GraphNode,
    GraphRelationship,
    VerificationStatus,
)


def make_relationship_id(rel_type: str, source_node_id: str, target_node_id: str, source_passage_id: Optional[str] = None) -> str:
    raw = f"{rel_type}|{source_node_id}|{target_node_id}|{source_passage_id or 'DOC'}"
    return f"REL-{hashlib.sha256(raw.encode('utf-8')).hexdigest()[:16]}"


def build_relationship(
    relationship_type: str,
    source_node: GraphNode,
    target_node: GraphNode,
    source_document_id: str,
    source_hash: str,
    assertion_origin: AssertionOrigin | str,
    extraction_method: str,
    confidence_score: float,
    verification_status: VerificationStatus | str,
    source_passage_id: Optional[str] = None,
    valid_from: Optional[str] = None,
    valid_until: Optional[str] = None,
    reviewer_reference: Optional[str] = None,
    relationship_id: Optional[str] = None,
    properties: Optional[Dict[str, Any]] = None,
) -> GraphRelationship:
    if relationship_type not in ALLOWED_RELATIONSHIP_TYPES:
        raise ValueError(f"Unsupported relationship_type: {relationship_type}")

    spec = ALLOWED_RELATIONSHIP_TYPES[relationship_type]
    if source_node.node_type not in spec["from"]:
        raise ValueError(
            f"Invalid source node type '{source_node.node_type}' for {relationship_type}; expected {spec['from']}"
        )
    if target_node.node_type not in spec["to"]:
        raise ValueError(
            f"Invalid target node type '{target_node.node_type}' for {relationship_type}; expected {spec['to']}"
        )

    origin_enum = AssertionOrigin(assertion_origin)
    status_enum = VerificationStatus(verification_status)

    rel_id = relationship_id or make_relationship_id(
        relationship_type, source_node.node_id, target_node.node_id, source_passage_id
    )

    return GraphRelationship(
        relationship_id=rel_id,
        relationship_type=relationship_type,
        source_node_id=source_node.node_id,
        target_node_id=target_node.node_id,
        source_passage_id=source_passage_id,
        source_document_id=source_document_id,
        source_hash=source_hash,
        assertion_origin=origin_enum,
        extraction_method=extraction_method,
        confidence_score=confidence_score,
        verification_status=status_enum,
        valid_from=valid_from,
        valid_until=valid_until,
        reviewer_reference=reviewer_reference,
        properties=properties or {},
    )
