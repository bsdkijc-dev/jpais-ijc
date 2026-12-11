"""Detects canonical Indonesian judgment sections without assuming fixed order."""

from __future__ import annotations

import re
from typing import Any


SECTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("CASE_IDENTIFICATION", re.compile(r"(?im)^(PUTUSAN|IDENTITAS\s+PERKARA)\b.*$")),
    ("PROCEDURAL_HISTORY", re.compile(r"(?im)^(RIWAYAT\s+PERKARA|RIWAYAT\s+PROSEDURAL)\b.*$")),
    ("DUDUK_PERKARA", re.compile(r"(?im)^(?:TENTANG\s+)?DUDUK\s+PERKARA(?:NYA)?\b.*$")),
    ("PEMBUKTIAN", re.compile(r"(?im)^(PEMBUKTIAN|ALAT\s+BUKTI)\b.*$")),
    ("PERTIMBANGAN_HUKUM", re.compile(r"(?im)^(?:TENTANG\s+)?PERTIMBANGAN\s+HUKUM(?:NYA)?\b.*$")),
    ("AMAR_PUTUSAN", re.compile(r"(?im)^(?:M\s*E\s*N\s*G\s*A\s*D\s*I\s*L\s*I|AMAR\s+PUTUSAN)\b.*$")),
    ("SEPARATE_OPINION", re.compile(r"(?im)^(PENDAPAT\s+BERBEDA|DISSENTING\s+OPINION|CONCURRING\s+OPINION)\b.*$")),
]


def detect_sections(text: str) -> list[dict[str, Any]]:
    """Detect section boundaries with exact character offsets."""
    matches: list[tuple[int, str, str]] = []
    for label, pattern in SECTION_PATTERNS:
        for m in pattern.finditer(text):
            matches.append((m.start(), label, m.group(0).strip()))

    if not matches:
        return [
            {
                "section_label": "UNSEGMENTED_BODY",
                "header_text": "",
                "section_order": 1,
                "start_character": 0,
                "end_character": len(text),
                "segment_text": text,
            }
        ]

    matches.sort(key=lambda x: x[0])
    sections: list[dict[str, Any]] = []
    if matches[0][0] > 0:
        preamble = text[: matches[0][0]]
        if preamble.strip():
            sections.append(
                {
                    "section_label": "PREAMBLE",
                    "header_text": "",
                    "section_order": 0,
                    "start_character": 0,
                    "end_character": matches[0][0],
                    "segment_text": preamble,
                }
            )

    for idx, (start, label, header) in enumerate(matches):
        end = matches[idx + 1][0] if idx + 1 < len(matches) else len(text)
        sections.append(
            {
                "section_label": label,
                "header_text": header,
                "section_order": idx + 1,
                "start_character": start,
                "end_character": end,
                "segment_text": text[start:end],
            }
        )
    return sections
