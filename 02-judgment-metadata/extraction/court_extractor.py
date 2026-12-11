"""Pattern-based Indonesian court name extractor."""

import re
from dataclasses import dataclass
from typing import List

from extraction.pdf_text_extractor import PageText


@dataclass(frozen=True)
class CourtCandidate:
    value: str
    page_number: int
    section: str
    extraction_method: str
    confidence: float
    confidence_reason: str


_COURT_PATTERN = re.compile(
    r"\b(Mahkamah\s+Agung(?:\x20+Republik\x20+Indonesia)?|"
    r"Mahkamah\s+Konstitusi(?:\x20+Republik\x20+Indonesia)?|"
    r"Pengadilan\x20+Tinggi(?:\x20+Agama|\x20+Tata\x20+Usaha\x20+Negara)?\x20+[A-Z][A-Za-z\x20]{2,30}|"
    r"Pengadilan\x20+Negeri\x20+[A-Z][A-Za-z\x20]{2,30}|"
    r"Pengadilan\x20+Agama\x20+[A-Z][A-Za-z\x20]{2,30}|"
    r"Pengadilan\x20+Tata\x20+Usaha\x20+Negara\x20+[A-Z][A-Za-z\x20]{2,30}|"
    r"Pengadilan\x20+Pajak)\b",
    re.MULTILINE,
)


def extract_court_candidates(pages: List[PageText]) -> List[CourtCandidate]:
    """Extract court name candidates from PDF pages."""
    candidates: List[CourtCandidate] = []
    seen = set()
    for page in pages:
        for match in _COURT_PATTERN.finditer(page.text):
            val = " ".join(match.group(1).split()).strip(".,;:")
            if val and val not in seen:
                seen.add(val)
                conf = 0.78 if page.is_ocr else 0.95
                candidates.append(
                    CourtCandidate(
                        value=val,
                        page_number=page.page_number,
                        section="Document heading" if page.page_number == 1 else f"Page {page.page_number}",
                        extraction_method="regex_indonesian_court_name",
                        confidence=conf,
                        confidence_reason="Matched Indonesian court naming pattern",
                    )
                )
    return candidates
