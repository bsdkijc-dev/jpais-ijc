"""Non-destructive local PDF inspection utility using pypdf."""

from __future__ import annotations

import sqlite3
import uuid
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from pypdf import PdfReader

from services.corpus_registry import log_audit, transaction, utc_now_iso

SUSPICIOUS_PDF_TOKENS = (b"/JavaScript", b"/JS", b"/EmbeddedFile", b"/Launch", b"/OpenAction")


@dataclass
class PDFInspectionResult:
    valid_pdf_signature: bool
    is_readable: bool
    page_count: int
    file_size_bytes: int
    is_encrypted: bool
    has_extractable_text: bool
    blank_page_count: int
    is_scan_only: bool
    is_corrupted: bool
    has_unexpected_embedded_content: bool
    document_type: str
    inspection_notes: str
    extracted_text_sample: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def inspect_pdf(file_path: str | Path) -> PDFInspectionResult:
    """Inspect a PDF file read-only without modifying the original file."""
    path = Path(file_path)
    if not path.is_file():
        return PDFInspectionResult(
            valid_pdf_signature=False,
            is_readable=False,
            page_count=0,
            file_size_bytes=0,
            is_encrypted=False,
            has_extractable_text=False,
            blank_page_count=0,
            is_scan_only=False,
            is_corrupted=True,
            has_unexpected_embedded_content=False,
            document_type="UNKNOWN",
            inspection_notes=f"File not found: {path}",
        )

    raw_bytes = path.read_bytes()
    file_size = len(raw_bytes)
    valid_sig = raw_bytes.lstrip().startswith(b"%PDF-")
    has_embedded = any(tok in raw_bytes for tok in SUSPICIOUS_PDF_TOKENS)

    if not valid_sig or file_size < 16:
        return PDFInspectionResult(
            valid_pdf_signature=False,
            is_readable=False,
            page_count=0,
            file_size_bytes=file_size,
            is_encrypted=False,
            has_extractable_text=False,
            blank_page_count=0,
            is_scan_only=False,
            is_corrupted=True,
            has_unexpected_embedded_content=has_embedded,
            document_type="UNKNOWN",
            inspection_notes="Missing valid %PDF- signature or file too small",
        )

    try:
        reader = PdfReader(str(path), strict=False)
        is_encrypted = bool(reader.is_encrypted)
        if is_encrypted:
            return PDFInspectionResult(
                valid_pdf_signature=True,
                is_readable=False,
                page_count=0,
                file_size_bytes=file_size,
                is_encrypted=True,
                has_extractable_text=False,
                blank_page_count=0,
                is_scan_only=False,
                is_corrupted=False,
                has_unexpected_embedded_content=has_embedded,
                document_type="UNKNOWN",
                inspection_notes="PDF is encrypted; decryption required via separate derivative",
            )

        pages = reader.pages
        page_count = len(pages)
        if page_count == 0:
            return PDFInspectionResult(
                valid_pdf_signature=True,
                is_readable=False,
                page_count=0,
                file_size_bytes=file_size,
                is_encrypted=False,
                has_extractable_text=False,
                blank_page_count=0,
                is_scan_only=False,
                is_corrupted=True,
                has_unexpected_embedded_content=has_embedded,
                document_type="UNKNOWN",
                inspection_notes="PDF has zero pages",
            )

        text_pages = 0
        blank_pages = 0
        image_pages = 0
        samples: list[str] = []

        for page in pages:
            txt = (page.extract_text() or "").strip()
            has_images = len(getattr(page, "images", [])) > 0
            if txt:
                text_pages += 1
                if len(" ".join(samples)) < 2000:
                    samples.append(txt)
            elif has_images:
                image_pages += 1
            else:
                blank_pages += 1

        has_text = text_pages > 0
        is_scan_only = (not has_text) and (image_pages > 0)

        if text_pages == page_count:
            doc_type = "TEXT_PDF"
        elif is_scan_only:
            doc_type = "SCANNED_PDF" if image_pages == page_count else "IMAGE_ONLY"
        elif text_pages > 0 and (image_pages > 0 or blank_pages > 0):
            doc_type = "MIXED_PDF"
        elif blank_pages == page_count:
            doc_type = "UNKNOWN"
        else:
            doc_type = "IMAGE_ONLY"

        notes = (
            f"pages={page_count}, text_pages={text_pages}, "
            f"image_only_pages={image_pages}, blank_pages={blank_pages}"
        )
        return PDFInspectionResult(
            valid_pdf_signature=True,
            is_readable=True,
            page_count=page_count,
            file_size_bytes=file_size,
            is_encrypted=False,
            has_extractable_text=has_text,
            blank_page_count=blank_pages,
            is_scan_only=is_scan_only,
            is_corrupted=False,
            has_unexpected_embedded_content=has_embedded,
            document_type=doc_type,
            inspection_notes=notes,
            extracted_text_sample="\n".join(samples)[:4000],
        )
    except Exception as exc:
        return PDFInspectionResult(
            valid_pdf_signature=valid_sig,
            is_readable=False,
            page_count=0,
            file_size_bytes=file_size,
            is_encrypted=False,
            has_extractable_text=False,
            blank_page_count=0,
            is_scan_only=False,
            is_corrupted=True,
            has_unexpected_embedded_content=has_embedded,
            document_type="UNKNOWN",
            inspection_notes=f"PDF parse error: {exc}",
        )


def record_pdf_inspection(
    conn: sqlite3.Connection,
    corpus_document_id: str,
    result: PDFInspectionResult,
    actor_id: str = "pdf_inspector",
) -> str:
    inspection_id = f"INSP-{uuid.uuid4().hex[:12].upper()}"
    now = utc_now_iso()

    new_integrity = "CORRUPTED" if result.is_corrupted else ("QUARANTINED" if result.has_unexpected_embedded_content else "VALID")
    new_proc = "QUARANTINED" if (result.is_corrupted or result.has_unexpected_embedded_content) else "INSPECTED"

    with transaction(conn):
        conn.execute(
            """
            INSERT INTO pdf_inspections (
                inspection_id, corpus_document_id, valid_pdf_signature, is_readable,
                page_count, file_size_bytes, is_encrypted, has_extractable_text,
                blank_page_count, is_scan_only, is_corrupted,
                has_unexpected_embedded_content, document_type, inspection_notes, inspected_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                inspection_id,
                corpus_document_id,
                int(result.valid_pdf_signature),
                int(result.is_readable),
                result.page_count,
                result.file_size_bytes,
                int(result.is_encrypted),
                int(result.has_extractable_text),
                result.blank_page_count,
                int(result.is_scan_only),
                int(result.is_corrupted),
                int(result.has_unexpected_embedded_content),
                result.document_type,
                result.inspection_notes,
                now,
            ),
        )
        conn.execute(
            """
            UPDATE corpus_documents
            SET document_integrity_status = ?, processing_status = ?, updated_at = ?
            WHERE corpus_document_id = ?
            """,
            (new_integrity, new_proc, now, corpus_document_id),
        )
        log_audit(
            conn,
            actor_id=actor_id,
            action="PDF_INSPECTION",
            entity_type="DOCUMENT",
            entity_id=corpus_document_id,
            previous_state=None,
            new_state={
                "document_type": result.document_type,
                "document_integrity_status": new_integrity,
                "is_corrupted": result.is_corrupted,
            },
            details=result.inspection_notes,
        )
    return inspection_id
