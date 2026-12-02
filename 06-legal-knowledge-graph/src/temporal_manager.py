"""Temporal legal knowledge management: point-in-time validity and amendment chains."""

from __future__ import annotations

from typing import List, Optional

from src.graph_manager import GraphBackend
from src.graph_schema import GraphNode, GraphRelationship


def is_effective_on_date(
    effective_from: Optional[str],
    effective_until: Optional[str],
    target_date: str,
) -> bool:
    if effective_from and target_date < effective_from:
        return False
    if effective_until and target_date > effective_until:
        return False
    return True


def validate_temporal_interval(effective_from: Optional[str], effective_until: Optional[str]) -> bool:
    if effective_from and effective_until:
        return effective_from <= effective_until
    return True


def get_provisions_effective_on(backend: GraphBackend, target_date: str) -> List[GraphNode]:
    provisions = backend.get_all_nodes("LegalProvision")
    return [
        p
        for p in provisions
        if is_effective_on_date(
            p.properties.get("effective_from"),
            p.properties.get("effective_until"),
            target_date,
        )
    ]


def get_temporal_chains(backend: GraphBackend) -> List[GraphRelationship]:
    temporal_types = {"AMENDS", "REPEALS", "REPLACES", "SUPERSEDES"}
    return [r for r in backend.get_all_relationships() if r.relationship_type in temporal_types]
