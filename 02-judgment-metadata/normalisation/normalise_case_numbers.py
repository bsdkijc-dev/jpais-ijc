"""Deterministic case number normalisation for Indonesian judicial records."""

import re
from dataclasses import dataclass
from typing import Optional

from normalisation.normalise_text import normalise_whitespace


@dataclass(frozen=True)
class CaseNumberNormalisationResult:
    original: Optional[str]
    normalised: Optional[str]
    is_valid_format: bool
    notes: str


# Matches standard Indonesian court case numbers such as:
# 123/Pdt.G/2024/PN Jkt.Pst
# 45/Pid.Sus-TPK/2023/PN.Jkt.Pst
# 1020 K/Pdt/2024
# 15/PUU-XXI/2023
# 12 PK/Pid.Sus/2024
_STANDARD_SLASH_PATTERN = re.compile(
    r"^(?:Nomor\s+|No\.?\s+)?(\d+[A-Za-z]?)\s*/\s*([A-Za-z0-9.\-]+)\s*/\s*(\d{4})(?:\s*/\s*(.+))?$",
    re.IGNORECASE,
)
_SUPREME_PREFIX_PATTERN = re.compile(
    r"^(?:Nomor\s+|No\.?\s+)?(\d+)\s+(K|PK)\s*/\s*([A-Za-z0-9.\-]+)\s*/\s*(\d{4})$",
    re.IGNORECASE,
)


def normalise_case_number(raw: Optional[str]) -> CaseNumberNormalisationResult:
    """
    Normalise an Indonesian court case number deterministically.

    Rules:
    - Preserve original text unchanged.
    - Normalise whitespace and remove leading 'Nomor '/'No. ' label if present.
    - Standardise slash spacing ('/' without surrounding spaces).
    - Preserve meaningful prefixes/suffixes (e.g., K, PK, Pdt.G, Pid.Sus-TPK, court suffix).
    - Never collapse distinct case numbers merely because numeric components match.
    """
    if raw is None:
        return CaseNumberNormalisationResult(None, None, False, "Input is None")

    cleaned = normalise_whitespace(raw)
    if not cleaned:
        return CaseNumberNormalisationResult(raw, None, False, "Empty after whitespace normalisation")

    m_sup = _SUPREME_PREFIX_PATTERN.match(cleaned)
    if m_sup:
        num, stage, ctype, year = m_sup.groups()
        norm = f"{num} {stage.upper()}/{ctype}/{year}"
        return CaseNumberNormalisationResult(raw, norm, True, "Matched Supreme Court K/PK pattern")

    m_std = _STANDARD_SLASH_PATTERN.match(cleaned)
    if m_std:
        num, ctype, year, court_suffix = m_std.groups()
        if court_suffix:
            suffix_clean = normalise_whitespace(court_suffix)
            norm = f"{num}/{ctype}/{year}/{suffix_clean}"
        else:
            norm = f"{num}/{ctype}/{year}"
        return CaseNumberNormalisationResult(raw, norm, True, "Matched standard slash case number pattern")

    return CaseNumberNormalisationResult(
        raw,
        None,
        False,
        "Does not match known Indonesian case number patterns; preserved original only",
    )
