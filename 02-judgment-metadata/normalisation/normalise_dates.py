"""Deterministic Indonesian and ISO date normalisation utilities."""

import datetime as dt
import re
from dataclasses import dataclass
from typing import Optional

from normalisation.normalise_text import normalise_whitespace

INDONESIAN_MONTHS = {
    "januari": 1, "jan": 1,
    "februari": 2, "feb": 2, "pebruari": 2,
    "maret": 3, "mar": 3,
    "april": 4, "apr": 4,
    "mei": 5,
    "juni": 6, "jun": 6,
    "juli": 7, "jul": 7,
    "agustus": 8, "agu": 8, "ags": 8, "agst": 8,
    "september": 9, "sep": 9, "sept": 9,
    "oktober": 10, "okt": 10,
    "november": 11, "nov": 11, "nopember": 11, "nop": 11,
    "desember": 12, "des": 12,
}

_ISO_PATTERN = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
_DMY_TEXT_PATTERN = re.compile(r"^(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})$")
_NUMERIC_SLASH_DASH_PATTERN = re.compile(r"^(\d{1,2})[/\-](\d{1,2})[/\-](\d{4})$")


@dataclass(frozen=True)
class DateNormalisationResult:
    original: Optional[str]
    iso_date: Optional[str]
    is_valid: bool
    is_ambiguous: bool
    notes: str


def normalise_date(raw: Optional[str], assume_dmy_numeric: bool = False) -> DateNormalisationResult:
    """
    Convert a verified date string to ISO 8601 (YYYY-MM-DD).

    - Preserves original string.
    - Supports Indonesian month names.
    - Flags ambiguous numeric dates (e.g. 05/06/2024 where both <= 12) unless assume_dmy_numeric=True.
    - Never guesses missing day, month, or year.
    """
    if raw is None:
        return DateNormalisationResult(None, None, False, False, "Input is None")

    cleaned = normalise_whitespace(raw)
    if not cleaned:
        return DateNormalisationResult(raw, None, False, False, "Empty date string")

    m_iso = _ISO_PATTERN.match(cleaned)
    if m_iso:
        y, m, d = map(int, m_iso.groups())
        try:
            parsed = dt.date(y, m, d)
            return DateNormalisationResult(raw, parsed.isoformat(), True, False, "ISO 8601 date")
        except ValueError as exc:
            return DateNormalisationResult(raw, None, False, False, f"Invalid calendar date: {exc}")

    m_id = _DMY_TEXT_PATTERN.match(cleaned)
    if m_id:
        day_s, month_s, year_s = m_id.groups()
        month_num = INDONESIAN_MONTHS.get(month_s.lower())
        if month_num is None:
            return DateNormalisationResult(raw, None, False, False, f"Unrecognised month name: {month_s}")
        try:
            parsed = dt.date(int(year_s), month_num, int(day_s))
            return DateNormalisationResult(raw, parsed.isoformat(), True, False, "Indonesian DD Month YYYY date")
        except ValueError as exc:
            return DateNormalisationResult(raw, None, False, False, f"Invalid calendar date: {exc}")

    m_num = _NUMERIC_SLASH_DASH_PATTERN.match(cleaned)
    if m_num:
        p1, p2, year = map(int, m_num.groups())
        if p1 <= 12 and p2 <= 12 and p1 != p2 and not assume_dmy_numeric:
            return DateNormalisationResult(
                raw,
                None,
                False,
                True,
                f"Ambiguous numeric date ({p1:02d}/{p2:02d}/{year}): DD/MM vs MM/DD cannot be determined without explicit convention",
            )
        # Unambiguous DMY when p1 > 12, or when p1 == p2, or when assume_dmy_numeric=True
        if p1 > 12 or p1 == p2 or assume_dmy_numeric:
            try:
                parsed = dt.date(year, p2, p1)
                return DateNormalisationResult(raw, parsed.isoformat(), True, False, "Numeric DD/MM/YYYY date")
            except ValueError as exc:
                return DateNormalisationResult(raw, None, False, False, f"Invalid calendar date: {exc}")
        # p2 > 12 implies MM/DD/YYYY
        try:
            parsed = dt.date(year, p1, p2)
            return DateNormalisationResult(raw, parsed.isoformat(), True, False, "Numeric MM/DD/YYYY date (second part > 12)")
        except ValueError as exc:
            return DateNormalisationResult(raw, None, False, False, f"Invalid calendar date: {exc}")

    return DateNormalisationResult(
        raw,
        None,
        False,
        False,
        "Incomplete or unrecognised date format; missing components are not guessed",
    )
