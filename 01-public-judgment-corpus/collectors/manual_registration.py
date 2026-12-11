"""Method A: Manual registration of an existing judgment document and its source metadata."""

from __future__ import annotations

import sqlite3
import uuid
from pathlib import Path
from typing import Any

from processing.hash_documents import compute_sha256
from services.corpus_registry import register_document, utc_now_iso


def register_manual_document(
    conn: sqlite3.Connection,
    source_id: str,
    file_path: str | Path,
    source_document_name: str,
    operator_id: str,
    source_url: str | None = None,
    court_name: str | None = None,
    case_number: str | None = None,
    judgment_date: str | None = None,
    case_type: str | None = None,
    is_synthetic: bool = False,
    corpus_document_id: str | None = None,
) -> str:
    """Register an existing local document manually into the corpus registry."""
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Document not found: {path}")

    sha256 = compute_sha256(path)
    prefix = "CORPUS-SYN-" if is_synthetic else "CORPUS-"
    doc_id = corpus_document_id or f"{prefix}{uuid.uuid4().hex[:10].upper()}"

    doc_data: dict[str, Any] = {
        "corpus_document_id": doc_id,
        "source_document_name": source_document_name,
        "source_id": source_id,
        "source_url": source_url,
        "original_filename": path.name,
        "local_storage_path": str(path),
        "file_size_bytes": path.stat().st_size,
        "mime_type": "application/pdf" if path.suffix.lower() == ".pdf" else "application/octet-stream",
        "sha256": sha256,
        "imported_at": utc_now_iso(),
        "import_method": "MANUAL_REGISTRATION",
        "court_name": court_name,
        "case_number": case_number,
        "judgment_date": judgment_date,
        "case_type": case_type,
        "is_synthetic": is_synthetic,
    }

    return register_document(
        conn,
        doc_data=doc_data,
        actor_id=operator_id,
        custody_note="Manual operator registration",
    )
