"""Pattern-based Indonesian case number candidate extractor."""

import re
from dataclasses import dataclass
from typing import List

from extraction.pdf_text_extractor import PageText


@dataclass(frozen=True)
class CaseNumberCandidate:
    value: str
    page_number: int
    section: str
    extraction_method: str
    confidence: float
    confidence_reason: str


_CASE_PATTERNS = [
    (
        re.compile(
            r"(?:Nomor|No\.?)\s*[:\-]?\s*(\d+\s+(?:K|PK)/[A-Za-z0-9.\-]+/\d{4})",
            re.IGNORECASE,
        ),
        "regex_supreme_case_number",
        0.96,
        "Matched explicit Nomor/No. Supreme Court K/PK pattern",
    ),
    (
        re.compile(
            r"(?:Nomor|No\.?)\s*[:\-]?\s*(\d+[A-Za-z]?/[A-Za-z0-9.\-]+/\d{4}(?:/(?:PN|PA|PT|PTUN|MK)[A-Za-z0-9.\x20]{0,25})?)",
        ),
        "regex_standard_case_number",
        0.95,
        "Matched explicit Nomor/No. standard slash case number pattern",
    ),
]


def extract_case_number_candidates(pages: List[PageText]) -> List[CaseNumberCandidate]:
    """Extract case number candidates with exact page provenance."""
    candidates: List[CaseNumberCandidate] = []
    seen = set()
    for page in pages:
        for pattern, method, conf, reason in _CASE_PATTERNS:
            for match in pattern.finditer(page.text):
                val = " ".join(match.group(1).split()).strip(".,;")
                if val and val not in seen:
                    seen.add(val)
                    adj_conf = min(conf, 0.78) if page.is_ocr else conf
                    adj_reason = f"{reason} (OCR-derived, requires validation)" if page.is_ocr else reason
                    candidates.append(
                        CaseNumberCandidate(
                            value=val,
                            page_number=page.page_number,
                            section="Document heading" if page.page_number == 1 else f"Page {page.page_number} body",
                            extraction_method=method,
                            confidence=adj_conf,
                            confidence_reason=adj_reason,
                        )
                    )
    return candidates
