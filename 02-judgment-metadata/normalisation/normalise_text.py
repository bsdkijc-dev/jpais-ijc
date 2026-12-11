"""Deterministic text normalisation utilities for JPAIS-IJC metadata."""

import re
import unicodedata
from typing import Optional


def normalise_whitespace(text: Optional[str]) -> Optional[str]:
    """Collapse consecutive whitespace and strip leading/trailing whitespace."""
    if text is None:
        return None
    cleaned = unicodedata.normalize("NFC", text)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned if cleaned else None


def strip_control_chars(text: Optional[str]) -> Optional[str]:
    """Remove non-printable control characters while preserving standard whitespace."""
    if text is None:
        return None
    return "".join(ch for ch in text if ch == "\n" or ch == "\t" or not unicodedata.category(ch).startswith("C"))
