"""Node construction with stable identifiers, controlled local IDs, and privacy safeguards."""

from __future__ import annotations

import hashlib
from typing import Any, Dict, Optional

from src.graph_schema import (
    NODE_ID_FIELDS,
    DataClassification,
    GraphNode,
)

SENSITIVE_PII_KEYS = {"nik", "ktp", "phone_number", "telephone", "home_address", "bank_account", "password"}


def generate_controlled_local_id(node_type: str, seed_text: str) -> str:
    """Create a deterministic local identifier when an upstream verified ID is absent."""
    digest = hashlib.sha256(f"{node_type}:{seed_text}".encode("utf-8")).hexdigest()[:12]
    prefix = node_type.upper()[:6]
    return f"LOCAL-{prefix}-{digest}"


def build_node(
    node_type: str,
    properties: Dict[str, Any],
    data_classification: DataClassification = DataClassification.S0,
    allow_local_id: bool = False,
) -> GraphNode:
    if node_type not in NODE_ID_FIELDS:
        raise ValueError(f"Invalid node_type: {node_type}")

    # Privacy safeguard: reject raw PII keys
    for key in properties:
        if key.lower() in SENSITIVE_PII_KEYS:
            raise ValueError(f"Sensitive PII field '{key}' is prohibited in graph nodes.")

    id_field = NODE_ID_FIELDS[node_type]
    props = dict(properties)

    if not props.get(id_field):
        if not allow_local_id:
            raise ValueError(f"Missing required stable identifier '{id_field}' for {node_type}.")
        seed = str(props.get("preferred_label") or props.get("source_identifier") or props)
        props[id_field] = generate_controlled_local_id(node_type, seed)
        props["id_provenance"] = "CONTROLLED_LOCAL_ID"

    node_id = str(props[id_field])

    if data_classification == DataClassification.S0:
        props.setdefault("synthetic_label", "SYNTHETIC — NOT AN OFFICIAL LEGAL RECORD")

    props["data_classification"] = data_classification.value

    return GraphNode(
        node_id=node_id,
        node_type=node_type,
        data_classification=data_classification,
        properties=props,
    )
