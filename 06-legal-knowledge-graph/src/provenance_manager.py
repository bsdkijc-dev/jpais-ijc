"""Provenance verification and source-hash utilities."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Dict, List

from src.graph_manager import GraphBackend
from src.graph_schema import AssertionOrigin, VerificationStatus


def compute_sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compute_sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def audit_provenance(backend: GraphBackend) -> Dict[str, object]:
    rels = backend.get_all_relationships()
    passages = {n.node_id for n in backend.get_all_nodes("SourcePassage")}

    missing_hash = []
    missing_passage = []
    unverified_rels = []
    ai_suggested_rels = []

    for r in rels:
        if not r.source_hash or not r.source_document_id:
            missing_hash.append(r.relationship_id)
        if r.source_passage_id and r.source_passage_id not in passages:
            missing_passage.append(r.relationship_id)
        if r.verification_status in {VerificationStatus.UNVERIFIED, VerificationStatus.PENDING_HUMAN_REVIEW}:
            unverified_rels.append(r.relationship_id)
        if r.assertion_origin == AssertionOrigin.AI_SUGGESTED:
            ai_suggested_rels.append(r.relationship_id)

    return {
        "total_relationships": len(rels),
        "missing_hash_or_doc": missing_hash,
        "broken_passage_refs": missing_passage,
        "unverified_count": len(unverified_rels),
        "unverified_relationship_ids": unverified_rels,
        "ai_suggested_count": len(ai_suggested_rels),
        "ai_suggested_relationship_ids": ai_suggested_rels,
        "source_passage_count": len(passages),
    }
