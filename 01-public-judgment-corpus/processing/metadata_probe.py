"""Non-destructive PDF metadata probe (read-only, never fabricates fields)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pypdf import PdfReader


def probe_pdf_metadata(file_path: str | Path) -> dict[str, Any]:
    """Extract embedded PDF document info dictionary without altering the source file."""
    path = Path(file_path)
    if not path.is_file():
        return {"error": f"File not found: {path}", "metadata": {}}

    try:
        reader = PdfReader(str(path), strict=False)
        if reader.is_encrypted:
            return {"encrypted": True, "metadata": {}}
        raw_meta = reader.metadata or {}
        cleaned: dict[str, str] = {}
        for k, v in raw_meta.items():
            key = str(k).lstrip("/")
            if v is not None and str(v).strip():
                cleaned[key] = str(v).strip()
        return {
            "encrypted": False,
            "page_count": len(reader.pages),
            "metadata": cleaned,
        }
    except Exception as exc:
        return {"error": str(exc), "metadata": {}}
