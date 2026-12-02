"""Leakage-safe grouped and chronological dataset splitters."""

from __future__ import annotations

import hashlib
from typing import Any

from src.core.exceptions import DataLeakageError


def grouped_split(
    records: list[dict[str, Any]],
    group_field: str = "group_key",
    ratios: tuple[float, float, float] = (0.6, 0.2, 0.2),
) -> dict[str, list[dict[str, Any]]]:
    """Deterministically assign records by group_key so related/duplicate judgments stay together."""
    if abs(sum(ratios) - 1.0) > 1e-6:
        raise ValueError("Split ratios must sum to 1.0")

    splits: dict[str, list[dict[str, Any]]] = {"train": [], "validation": [], "test": []}
    train_cut = ratios[0]
    val_cut = ratios[0] + ratios[1]

    for rec in records:
        gkey = str(rec.get(group_field) or rec.get("record_id"))
        bucket = int(hashlib.sha256(gkey.encode("utf-8")).hexdigest()[:8], 16) / 0xFFFFFFFF
        if bucket < train_cut:
            splits["train"].append(rec)
        elif bucket < val_cut:
            splits["validation"].append(rec)
        else:
            splits["test"].append(rec)

    verify_no_group_leakage(splits, group_field=group_field)
    return splits


def chronological_split(
    records: list[dict[str, Any]],
    date_field: str = "judgment_date",
    train_end_date: str = "2023-12-31",
    val_end_date: str = "2024-12-31",
) -> dict[str, list[dict[str, Any]]]:
    """Split strictly by date so future rulings never appear in train/validation."""
    splits: dict[str, list[dict[str, Any]]] = {"train": [], "validation": [], "test": []}
    for rec in records:
        dt = str(rec.get(date_field) or "")
        if not dt:
            splits["test"].append(rec)
        elif dt <= train_end_date:
            splits["train"].append(rec)
        elif dt <= val_end_date:
            splits["validation"].append(rec)
        else:
            splits["test"].append(rec)
    return splits


def verify_no_group_leakage(
    splits: dict[str, list[dict[str, Any]]],
    group_field: str = "group_key",
) -> None:
    seen: dict[str, str] = {}
    for split_name, items in splits.items():
        for rec in items:
            gkey = str(rec.get(group_field) or rec.get("record_id"))
            if gkey in seen and seen[gkey] != split_name:
                raise DataLeakageError(
                    f"Group {gkey!r} leaked across splits {seen[gkey]!r} and {split_name!r}."
                )
            seen[gkey] = split_name
