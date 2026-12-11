"""Hierarchy and relationship integrity validator (pure-Python graph checks)."""

from __future__ import annotations

import sqlite3
from collections import defaultdict
from typing import Dict, List, Set

from .models import ValidationIssue


def validate_hierarchy(conn: sqlite3.Connection) -> List[ValidationIssue]:
    issues: List[ValidationIssue] = []

    concept_ids: Set[str] = {
        r["concept_id"] for r in conn.execute("SELECT concept_id FROM concepts").fetchall()
    }
    rels = conn.execute("SELECT * FROM concept_relationships").fetchall()

    broader_graph: Dict[str, List[str]] = defaultdict(list)
    connected: Set[str] = set()
    pair_types: Dict[tuple[str, str], Set[str]] = defaultdict(set)

    for rel in rels:
        src = rel["source_concept_id"]
        tgt = rel["target_concept_id"]
        rtype = rel["relationship_type"]

        if src not in concept_ids or tgt not in concept_ids:
            issues.append(ValidationIssue(
                severity="ERROR", validator="hierarchy_validator", code="BROKEN_RELATIONSHIP_REF",
                concept_id=src, message=f"Relationship '{rel['relationship_id']}' references missing concept."
            ))
            continue

        if src == tgt:
            issues.append(ValidationIssue(
                severity="ERROR", validator="hierarchy_validator", code="SELF_REFERENTIAL_RELATIONSHIP",
                concept_id=src, message=f"Concept '{src}' cannot have relationship '{rtype}' to itself."
            ))

        connected.add(src)
        connected.add(tgt)
        pair_types[(src, tgt)].add(rtype)

        if rtype == "BROADER":
            broader_graph[src].append(tgt)
        elif rtype == "NARROWER":
            broader_graph[tgt].append(src)

    # Contradictory relationships check (e.g. both BROADER and NARROWER in same direction, or cycle A->B and B->A)
    for (src, tgt), types in pair_types.items():
        if "BROADER" in types and "NARROWER" in types:
            issues.append(ValidationIssue(
                severity="ERROR", validator="hierarchy_validator", code="CONTRADICTORY_RELATIONSHIP",
                concept_id=src, message=f"Contradictory BROADER and NARROWER between '{src}' and '{tgt}'."
            ))

    # Cycle detection via DFS on broader_graph
    state: Dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=visited

    def dfs(node: str, path: List[str]) -> None:
        state[node] = 1
        for nxt in broader_graph.get(node, []):
            if state.get(nxt, 0) == 1:
                issues.append(ValidationIssue(
                    severity="ERROR", validator="hierarchy_validator", code="HIERARCHICAL_CYCLE",
                    concept_id=node,
                    message=f"Hierarchical cycle detected involving: {' -> '.join(path + [nxt])}"
                ))
            elif state.get(nxt, 0) == 0:
                dfs(nxt, path + [nxt])
        state[node] = 2

    for cid in sorted(concept_ids):
        if state.get(cid, 0) == 0:
            dfs(cid, [cid])

    # Orphan concept warning (concepts with no broader/narrower/related links)
    for cid in sorted(concept_ids):
        if cid not in connected:
            issues.append(ValidationIssue(
                severity="WARNING", validator="hierarchy_validator", code="ORPHAN_CONCEPT",
                concept_id=cid,
                message=f"Concept '{cid}' has no hierarchical or associative relationships (standalone top concept)."
            ))

    return issues
