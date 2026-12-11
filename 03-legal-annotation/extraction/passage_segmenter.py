"""Segments judgment sections into traceable source passages."""

from __future__ import annotations

import re
import uuid
from typing import Any

from extraction.section_detector import detect_sections
from services.provenance_service import build_source_evidence


PAGE_MARKER_RE = re.compile(r"\[PAGE\s+(\d+)\]", re.IGNORECASE)


def segment_passages(
    text: str,
    *,
    document_id: str,
    judgment_id: str,
    ocr_status: str = "NATIVE_TEXT",
    ocr_uncertainty_note: str | None = None,
) -> list[dict[str, Any]]:
    """Split document text into paragraph-level passages with exact offsets and SHA-256 hashes."""
    sections = detect_sections(text)
    passages: list[dict[str, Any]] = []
    para_counter = 0

    for sec in sections:
        sec_label = sec["section_label"]
        sec_start = sec["start_character"]
        sec_text = sec["segment_text"]

        # Split on double newlines or single newlines with meaningful content
        cursor = 0
        for raw_block in re.split(r"(\n\s*\n|\n)", sec_text):
            if not raw_block or not raw_block.strip():
                cursor += len(raw_block)
                continue
            block_start = sec_start + cursor
            block_end = block_start + len(raw_block)
            cursor += len(raw_block)

            # Check optional [PAGE N] marker inside or preceding block
            page_match = PAGE_MARKER_RE.search(text[:block_start + len(raw_block)])
            page_num = int(page_match.group(1)) if page_match else None

            para_counter += 1
            para_id = f"p-{para_counter}"
            ev = build_source_evidence(
                document_id=document_id,
                judgment_id=judgment_id,
                section_label=sec_label,
                source_text=raw_block.strip(),
                start_character=block_start + (len(raw_block) - len(raw_block.lstrip())),
                end_character=block_start + len(raw_block.rstrip()),
                page_number=page_num,
                paragraph_identifier=para_id,
                passage_type=sec_label,
                extraction_method="PASSAGE_SEGMENTER_V1",
                ocr_status=ocr_status,
                ocr_uncertainty_note=ocr_uncertainty_note,
                verification_status="UNVERIFIED_CANDIDATE",
            )
            ev["passage_id"] = f"PSG-{judgment_id}-{para_counter:04d}-{uuid.uuid4().hex[:4].upper()}"
            passages.append(ev)

    return passages
