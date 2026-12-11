"""Pattern-based Indonesian judgment date candidate extractor."""

import re
from dataclasses import dataclass
from typing import List

from extraction.pdf_text_extractor import PageText
from normalisation.normalise_dates import INDONESIAN_MONTHS


@dataclass(frozen=True)
class DateCandidate:
    value: str
    page_number: int
    section: str
    extraction_method: str
    confidence: float
    confidence_reason: str


_MONTH_NAMES_REGEX = "|".join(sorted(INDONESIAN_MONTHS.keys(), key=len, reverse=True))
_DATE_CONTEXT_PATTERN = re.compile(
    rf"(?:tanggal|diputus(?:kan)?\s+pada\s+(?:hari\s+[A-Za-z]+,?\s+)?tanggal)\s*[:\-]?\s*(\d{{1,2}}\s+(?:{_MONTH_NAMES_REGEX})\s+\d{{4}})",
    re.IGNORECASE,
)
_STANDALONE_ID_DATE_PATTERN = re.compile(
    rf"\b(\d{{1,2}}\s+(?:{_MONTH_NAMES_REGEX})\s+\d{{4}})\b",
    re.IGNORECASE,
)


def extract_judgment_date_candidates(pages: List[PageText]) -> List[DateCandidate]:
    """Extract judgment date candidates with page provenance."""
    candidates: List[DateCandidate] = []
    seen = set()
    for page in pages:
        for match in _DATE_CONTEXT_PATTERN.finditer(page.text):
            val = match.group(1).strip()
            if val not in seen:
                seen.add(val)
                conf = 0.78 if page.is_ocr else 0.96
                candidates.append(
                    DateCandidate(
                        value=val,
                        page_number=page.page_number,
                        section="Decision pronouncement",
                        extraction_method="regex_contextual_indonesian_date",
                        confidence=conf,
                        confidence_reason="Matched explicit 'tanggal/diputus' Indonesian date phrase",
                    )
                )
        for match in _STANDALONE_ID_DATE_PATTERN.finditer(page.text):
            val = match.group(1).strip()
            if val not in seen:
                seen.add(val)
                conf = 0.70 if page.is_ocr else 0.82
                candidates.append(
                    DateCandidate(
                        value=val,
                        page_number=page.page_number,
                        section=f"Page {page.page_number}",
                        extraction_method="regex_standalone_indonesian_date",
                        confidence=conf,
                        confidence_reason="Matched standalone Indonesian date without pronouncement verb",
                    )
                )
    return candidates
