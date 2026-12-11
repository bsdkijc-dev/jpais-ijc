"""Method A (PDF text extraction) & Method C (scanned PDF detection / optional OCR hook).

Never modifies the original PDF file.
"""

import datetime as dt
import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional

import pypdf


@dataclass
class PageText:
    page_number: int
    text: str
    char_count: int
    is_ocr: bool = False


@dataclass
class PDFExtractionResult:
    document_id: str
    file_path: str
    source_document_hash: Optional[str]
    page_count: int
    pages: List[PageText] = field(default_factory=list)
    extraction_timestamp: str = ""
    extraction_tool: str = "pypdf"
    extraction_version: str = getattr(pypdf, "__version__", "unknown")
    extraction_status: str = "NOT_STARTED"  # EXTRACTED, EMPTY, SCANNED_NEEDS_OCR, OCR_EXTRACTED, FAILED
    ocr_status: str = "NOT_REQUIRED"  # NOT_REQUIRED, PENDING_OCR, OCR_COMPLETED_MACHINE_GENERATED, OCR_FAILED
    error_message: Optional[str] = None


def compute_sha256(file_path: Path) -> str:
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_pdf_text(
    pdf_path: str | Path,
    document_id: str,
    ocr_callback: Optional[Callable[[Path, int], str]] = None,
    min_chars_for_digital_text: int = 25,
) -> PDFExtractionResult:
    """
    Extract text page-by-page from an eligible PDF without modifying the source file.
    Detects corrupted PDFs, empty PDFs, and scanned/image-only PDFs.
    """
    path = Path(pdf_path)
    ts = dt.datetime.now(dt.timezone.utc).isoformat()

    if not path.exists() or not path.is_file():
        return PDFExtractionResult(
            document_id=document_id,
            file_path=str(path),
            source_document_hash=None,
            page_count=0,
            extraction_timestamp=ts,
            extraction_status="FAILED",
            error_message=f"File not found: {path}",
        )

    file_hash = compute_sha256(path)
    try:
        reader = pypdf.PdfReader(str(path))
        num_pages = len(reader.pages)
        if num_pages == 0:
            return PDFExtractionResult(
                document_id=document_id,
                file_path=str(path),
                source_document_hash=file_hash,
                page_count=0,
                extraction_timestamp=ts,
                extraction_status="EMPTY",
                error_message="PDF contains 0 pages",
            )

        pages: List[PageText] = []
        total_chars = 0
        has_images = False

        for idx, page in enumerate(reader.pages, start=1):
            txt = page.extract_text() or ""
            stripped = txt.strip()
            total_chars += len(stripped)
            try:
                if len(page.images) > 0:
                    has_images = True
            except Exception:
                pass
            pages.append(PageText(page_number=idx, text=txt, char_count=len(stripped), is_ocr=False))

        if total_chars < min_chars_for_digital_text:
            if has_images:
                if ocr_callback is not None:
                    ocr_pages: List[PageText] = []
                    for p in pages:
                        ocr_txt = ocr_callback(path, p.page_number)
                        ocr_pages.append(
                            PageText(
                                page_number=p.page_number,
                                text=ocr_txt,
                                char_count=len(ocr_txt.strip()),
                                is_ocr=True,
                            )
                        )
                    return PDFExtractionResult(
                        document_id=document_id,
                        file_path=str(path),
                        source_document_hash=file_hash,
                        page_count=num_pages,
                        pages=ocr_pages,
                        extraction_timestamp=ts,
                        extraction_status="OCR_EXTRACTED",
                        ocr_status="OCR_COMPLETED_MACHINE_GENERATED",
                    )
                return PDFExtractionResult(
                    document_id=document_id,
                    file_path=str(path),
                    source_document_hash=file_hash,
                    page_count=num_pages,
                    pages=pages,
                    extraction_timestamp=ts,
                    extraction_status="SCANNED_NEEDS_OCR",
                    ocr_status="PENDING_OCR",
                    error_message="PDF appears scanned/image-only with minimal embedded text",
                )

            return PDFExtractionResult(
                document_id=document_id,
                file_path=str(path),
                source_document_hash=file_hash,
                page_count=num_pages,
                pages=pages,
                extraction_timestamp=ts,
                extraction_status="EMPTY",
                ocr_status="NOT_REQUIRED",
                error_message="PDF yielded no extractable text",
            )

        return PDFExtractionResult(
            document_id=document_id,
            file_path=str(path),
            source_document_hash=file_hash,
            page_count=num_pages,
            pages=pages,
            extraction_timestamp=ts,
            extraction_status="EXTRACTED",
            ocr_status="NOT_REQUIRED",
        )
    except Exception as exc:
        return PDFExtractionResult(
            document_id=document_id,
            file_path=str(path),
            source_document_hash=file_hash,
            page_count=0,
            extraction_timestamp=ts,
            extraction_status="FAILED",
            error_message=f"Corrupted or unreadable PDF: {exc}",
        )
