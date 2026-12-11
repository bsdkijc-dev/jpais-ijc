"""Candidate extractor for Indonesian legislation and cited decision references."""

import re
from dataclasses import dataclass
from typing import List

from extraction.pdf_text_extractor import PageText


@dataclass(frozen=True)
class LegalReferenceCandidate:
    ref_type: str  # LEGISLATION, PRECEDENT
    value: str
    page_number: int
    confidence: float


_LEGISLATION_PATTERN = re.compile(
    r"\b((?:Undang-Undang|UU|Peraturan\s+Pemerintah|PP|Peraturan\s+Presiden|Perpres|"
    r"Peraturan\s+Mahkamah\s+Agung|PERMA|Kitab\s+Undang-Undang\s+Hukum\s+(?:Pidana|Perdata|Acara\s+Pidana))"
    r"(?:\s+Nomor\s+\d+\s+Tahun\s+\d{4})?)\b",
    re.IGNORECASE,
)

_CITED_DECISION_PATTERN = re.compile(
    r"\bPutusan\s+(?:Mahkamah\s+Agung|MK|Pengadilan\s+\w+)\s+Nomor\s+([0-9A-Za-z./\-]+(?:\s+(?:K|PK)/[A-Za-z0-9./\-]+)?)",
    re.IGNORECASE,
)


def extract_legal_references(pages: List[PageText]) -> List[LegalReferenceCandidate]:
    """Extract legislation and precedent references as unverified candidates."""
    results: List[LegalReferenceCandidate] = []
    seen = set()
    for page in pages:
        for m in _LEGISLATION_PATTERN.finditer(page.text):
            val = " ".join(m.group(1).split())
            key = ("LEGISLATION", val.lower())
            if key not in seen:
                seen.add(key)
                results.append(
                    LegalReferenceCandidate(
                        ref_type="LEGISLATION",
                        value=val,
                        page_number=page.page_number,
                        confidence=0.75 if page.is_ocr else 0.88,
                    )
                )
        for m in _CITED_DECISION_PATTERN.finditer(page.text):
            val = " ".join(m.group(1).split())
            key = ("PRECEDENT", val.lower())
            if key not in seen:
                seen.add(key)
                results.append(
                    LegalReferenceCandidate(
                        ref_type="PRECEDENT",
                        value=val,
                        page_number=page.page_number,
                        confidence=0.72 if page.is_ocr else 0.85,
                    )
                )
    return results
