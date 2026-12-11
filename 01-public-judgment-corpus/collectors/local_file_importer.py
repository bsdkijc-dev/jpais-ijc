"""Method B: Controlled local PDF file importer with non-overwriting immutable storage."""

from __future__ import annotations

import shutil
import sqlite3
import uuid
from pathlib import Path
from typing import Any

from processing.hash_documents import compute_sha256
from services.corpus_registry import register_document, utc_now_iso


def verify_pdf_signature(file_path: Path) -> bool:
    if file_path.suffix.lower() != ".pdf":
        return False
    with file_path.open("rb") as f:
        header = f.read(16)
    return header.lstrip().startswith(b"%PDF-")


def import_local_pdf(
    conn: sqlite3.Connection,
    source_file: str | Path,
    originals_dir: str | Path,
    source_id: str,
    operator_id: str,
    source_url: str | None = None,
    source_document_name: str | None = None,
    court_name: str | None = None,
    case_number: str | None = None,
    judgment_date: str | None = None,
    case_type: str | None = None,
    is_synthetic: bool = False,
    allow_duplicate: bool = False,
) -> dict[str, Any]:
    """Import a local PDF into immutable originals storage without overwriting existing files."""
    src_path = Path(source_file)
    if not src_path.is_file():
        raise FileNotFoundError(f"Source file not found: {src_path}")

    if not verify_pdf_signature(src_path):
        raise ValueError(f"Invalid PDF extension or missing %PDF- signature: {src_path.name}")

    sha256 = compute_sha256(src_path)

    existing_dup = conn.execute(
        "SELECT corpus_document_id, original_filename FROM corpus_documents WHERE sha256 = ?",
        (sha256,),
    ).fetchone()
    if existing_dup is not None and not allow_duplicate:
        return {
            "status": "DUPLICATE_DETECTED",
            "existing_corpus_document_id": existing_dup["corpus_document_id"],
            "sha256": sha256,
            "imported": False,
        }

    prefix = "CORPUS-SYN-" if is_synthetic else "CORPUS-"
    doc_id = f"{prefix}{uuid.uuid4().hex[:10].upper()}"
    dest_dir = Path(originals_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / f"{doc_id}__{src_path.name}"

    if dest_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing original document: {dest_path}")

    shutil.copy2(src_path, dest_path)

    doc_data: dict[str, Any] = {
        "corpus_document_id": doc_id,
        "source_document_name": source_document_name or src_path.stem,
        "source_id": source_id,
        "source_url": source_url,
        "original_filename": src_path.name,
        "local_storage_path": str(dest_path),
        "file_size_bytes": dest_path.stat().st_size,
        "mime_type": "application/pdf",
        "sha256": sha256,
        "imported_at": utc_now_iso(),
        "import_method": "LOCAL_FILE_IMPORT",
        "court_name": court_name,
        "case_number": case_number,
        "judgment_date": judgment_date,
        "case_type": case_type,
        "is_synthetic": is_synthetic,
    }

    register_document(
        conn,
        doc_data=doc_data,
        actor_id=operator_id,
        custody_note=f"Controlled local import from {src_path.name}",
    )

    return {
        "status": "IMPORTED",
        "corpus_document_id": doc_id,
        "local_storage_path": str(dest_path),
        "sha256": sha256,
        "imported": True,
        "duplicate_of": existing_dup["corpus_document_id"] if existing_dup else None,
    }
