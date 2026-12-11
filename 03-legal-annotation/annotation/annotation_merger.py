"""Detects duplicate and conflicting candidate annotations."""

from __future__ import annotations

from typing import Any


def detect_duplicates_and_conflicts(annotations: list[dict[str, Any]]) -> dict[str, Any]:
    """Identify exact duplicates (same judgment, type, passage hash, label) and semantic conflicts."""
    seen_keys: dict[tuple[str, str, str, str], str] = {}
    passage_types: dict[tuple[str, str], list[dict[str, Any]]] = {}

    duplicates: list[dict[str, str]] = []
    conflicts: list[dict[str, Any]] = []

    for ann in annotations:
        jid = ann["judgment_id"]
        atype = ann["annotation_type"]
        label = str(ann.get("content", {}).get("label", ""))
        for ev in ann.get("source_evidence", []):
            shash = ev.get("source_text_hash", "")
            dkey = (jid, atype, shash, label)
            if dkey in seen_keys:
                duplicates.append(
                    {
                        "existing_annotation_id": seen_keys[dkey],
                        "duplicate_annotation_id": ann["annotation_id"],
                        "judgment_id": jid,
                        "annotation_type": atype,
                    }
                )
            else:
                seen_keys[dkey] = ann["annotation_id"]

            pkey = (jid, shash)
            passage_types.setdefault(pkey, []).append(ann)

    # Conflict: same passage tagged as both PARTY_ALLEGATION and COURT_FINDING, or conflicting outcomes
    for (jid, shash), group in passage_types.items():
        types = {g["annotation_type"] for g in group}
        if "PARTY_ALLEGATION" in types and "COURT_FINDING" in types:
            conflicts.append(
                {
                    "conflict_type": "ALLEGATION_VS_FINDING_COLLISION",
                    "judgment_id": jid,
                    "source_text_hash": shash,
                    "annotation_ids": [g["annotation_id"] for g in group],
                }
            )
        if len(group) > 1 and len({g.get("content", {}).get("label") for g in group if g["annotation_type"] == "DISPOSITION"}) > 1:
            conflicts.append(
                {
                    "conflict_type": "CONFLICTING_DISPOSITION",
                    "judgment_id": jid,
                    "source_text_hash": shash,
                    "annotation_ids": [g["annotation_id"] for g in group],
                }
            )

    return {"duplicates": duplicates, "conflicts": conflicts}
