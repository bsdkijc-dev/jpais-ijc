"""Provenance capture and verification utilities."""

from __future__ import annotations

from typing import Any

from src.core.exceptions import ProvenanceError
from src.core.models import utc_now_iso


REQUIRED_PROVENANCE_FIELDS = (
    "source_reference",
    "source_hash",
    "adapter_mode",
)


def build_provenance_record(
    source_reference: str,
    source_hash: str,
    adapter_mode: str,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if not source_reference or not source_hash or len(source_hash) != 64:
        raise ProvenanceError(
            f"Invalid provenance: source_reference={source_reference!r}, source_hash={source_hash!r}"
        )
    rec: dict[str, Any] = {
        "source_reference": source_reference,
        "source_hash": source_hash,
        "adapter_mode": adapter_mode,
        "captured_at": utc_now_iso(),
    }
    if extra:
        rec.update(extra)
    return rec


def validate_provenance(record: dict[str, Any]) -> bool:
    for field in REQUIRED_PROVENANCE_FIELDS:
        if not record.get(field):
            return False
    return len(str(record["source_hash"])) == 64
