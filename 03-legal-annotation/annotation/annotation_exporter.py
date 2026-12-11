"""Controlled annotation exporter wrapper."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from services.export_service import export_dataset


def run_controlled_export(
    annotations: list[dict[str, Any]],
    output_dir: str | Path,
    export_tier: str,
    release_approval_reference: str | None = None,
    strict: bool = True,
) -> dict[str, Any]:
    return export_dataset(
        annotations=annotations,
        output_dir=output_dir,
        export_tier=export_tier,
        release_approval_reference=release_approval_reference,
        strict=strict,
    )
