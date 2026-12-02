"""Reproducible, idempotent graph ingestion pipeline with dry-run default and audit logging."""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from src import __version__
from src.graph_manager import GraphBackend
from src.graph_schema import DataClassification, GraphNode, GraphRelationship, utc_now_iso
from src.node_builder import build_node
from src.provenance_manager import compute_sha256_file
from src.relationship_builder import build_relationship


def validate_manifest(manifest_path: str | Path, require_human_approval: bool = True) -> Dict[str, Any]:
    path = Path(manifest_path)
    if not path.exists():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")
    manifest = yaml.safe_load(path.read_text(encoding="utf-8"))
    required = [
        "manifest_id",
        "schema_version",
        "dataset_classification",
        "dataset_path",
        "input_sha256",
        "human_approval_status",
    ]
    for key in required:
        if not manifest.get(key):
            raise ValueError(f"Manifest missing required field: {key}")

    if require_human_approval and manifest["human_approval_status"] != "APPROVED":
        raise PermissionError(
            f"Manifest '{manifest['manifest_id']}' is '{manifest['human_approval_status']}'; human approval required."
        )
    return manifest


def ingest_dataset(
    backend: GraphBackend,
    dataset_path: str | Path,
    manifest_id: Optional[str] = None,
    dry_run: bool = True,
) -> Dict[str, Any]:
    data_file = Path(dataset_path)
    if not data_file.exists():
        raise FileNotFoundError(f"Dataset file not found: {dataset_path}")

    input_hash = compute_sha256_file(data_file)
    payload = json.loads(data_file.read_text(encoding="utf-8"))

    raw_nodes = payload.get("nodes", [])
    raw_rels = payload.get("relationships", [])

    batch_id = f"BATCH-{uuid.uuid4().hex[:12].upper()}"
    accepted_nodes: List[GraphNode] = []
    accepted_rels: List[GraphRelationship] = []
    errors: List[Dict[str, str]] = []

    node_lookup: Dict[str, GraphNode] = {n.node_id: n for n in backend.get_all_nodes()}

    for idx, item in enumerate(raw_nodes):
        try:
            cls = DataClassification(item.get("data_classification", "S0"))
            node = build_node(
                node_type=item["node_type"],
                properties=item["properties"],
                data_classification=cls,
                allow_local_id=item.get("allow_local_id", False),
            )
            accepted_nodes.append(node)
            node_lookup[node.node_id] = node
        except Exception as exc:
            errors.append({"stage": "node", "index": str(idx), "error": str(exc)})

    for idx, item in enumerate(raw_rels):
        try:
            src_node = node_lookup.get(item["source_node_id"])
            dst_node = node_lookup.get(item["target_node_id"])
            if not src_node or not dst_node:
                raise ValueError(
                    f"Missing endpoint node(s): {item.get('source_node_id')} -> {item.get('target_node_id')}"
                )
            rel = build_relationship(
                relationship_type=item["relationship_type"],
                source_node=src_node,
                target_node=dst_node,
                source_document_id=item["source_document_id"],
                source_hash=item["source_hash"],
                assertion_origin=item["assertion_origin"],
                extraction_method=item["extraction_method"],
                confidence_score=float(item["confidence_score"]),
                verification_status=item["verification_status"],
                source_passage_id=item.get("source_passage_id"),
                valid_from=item.get("valid_from"),
                valid_until=item.get("valid_until"),
                reviewer_reference=item.get("reviewer_reference"),
                relationship_id=item.get("relationship_id"),
                properties=item.get("properties"),
            )
            accepted_rels.append(rel)
        except Exception as exc:
            errors.append({"stage": "relationship", "index": str(idx), "error": str(exc)})

    if not dry_run:
        for node in accepted_nodes:
            backend.upsert_node(node)
        for rel in accepted_rels:
            backend.upsert_relationship(rel)

    batch_record = {
        "batch_id": batch_id,
        "manifest_id": manifest_id,
        "input_hash": input_hash,
        "dry_run": dry_run,
        "total_records": len(raw_nodes) + len(raw_rels),
        "accepted_records": len(accepted_nodes) + len(accepted_rels),
        "rejected_records": len(errors),
        "errors": errors,
        "software_version": __version__,
        "processed_at": utc_now_iso(),
    }

    if not dry_run:
        backend.record_batch(batch_record)

    return batch_record
