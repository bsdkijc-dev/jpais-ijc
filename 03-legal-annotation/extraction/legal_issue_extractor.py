"""Extracts distinct legal issues from judicial passages without forcing unsupported categories."""

from __future__ import annotations

import re
from typing import Any


ISSUE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("JURISDICTION", re.compile(r"\b(kompetensi\s+absolut|kompetensi\s+relatif|kewenangan\s+mengadili|jurisdiction)\b", re.IGNORECASE)),
    ("STANDING", re.compile(r"\b(kedudukan\s+hukum|legal\s+standing)\b", re.IGNORECASE)),
    ("ADMISSIBILITY", re.compile(r"\b(tidak\s+dapat\s+diterima|niet\s+ontvankelijke|obscuur\s+libel|admissibility)\b", re.IGNORECASE)),
    ("BREACH_OF_OBLIGATION", re.compile(r"\b(wanprestasi|cidera\s+janji|breach\s+of\s+contract)\b", re.IGNORECASE)),
    ("LIABILITY", re.compile(r"\b(perbuatan\s+melawan\s+hukum|onrechtmatige\s+daad|liability)\b", re.IGNORECASE)),
    ("DAMAGES", re.compile(r"\b(ganti\s+rugi|kerugian\s+materiil|kerugian\s+immateriil|damages)\b", re.IGNORECASE)),
    ("ELEMENTS_OF_OFFENCE", re.compile(r"\b(unsur\s+pasal|terbukti\s+secara\s+sah\s+dan\s+meyakinkan|elements\s+of\s+the\s+offence)\b", re.IGNORECASE)),
    ("ADMINISTRATIVE_LEGALITY", re.compile(r"\b(Keputusan\s+Tata\s+Usaha\s+Negara|KTUN|AAUPB|asas-asas\s+umum\s+pemerintahan\s+yang\s+baik)\b", re.IGNORECASE)),
    ("TAXATION", re.compile(r"\b(Surat\s+Ketetapan\s+Pajak|SKP|keberatan\s+pajak|banding\s+pajak)\b", re.IGNORECASE)),
    ("CONSTITUTIONAL_ISSUE", re.compile(r"\b(bertentangan\s+dengan\s+UUD\s+1945|pengujian\s+undang-undang|constitutional)\b", re.IGNORECASE)),
    ("RELIGIOUS_FAMILY_LAW", re.compile(r"\b(Kompilasi\s+Hukum\s+Islam|cerai\s+gugat|cerai\s+talak|harta\s+bersama|waris)\b", re.IGNORECASE)),
]


def extract_legal_issues(passages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for p in passages:
        txt = p["source_text"]
        matched_cat = None
        for cat, pat in ISSUE_PATTERNS:
            if pat.search(txt):
                matched_cat = cat
                break

        if matched_cat is None and re.search(r"\b(pokok\s+sengketa|pokok\s+perkara|isu\s+hukum|legal\s+issue)\b", txt, re.IGNORECASE):
            matched_cat = "OTHER"

        if matched_cat is None:
            continue

        results.append(
            {
                "annotation_type": "LEGAL_ISSUE",
                "semantic_category": "LEGAL_ISSUE",
                "issue_category": matched_cat,
                "label": matched_cat,
                "description": f"Legal issue ({matched_cat}) identified in {p['section_label']}.",
                "court_addressed": p["section_label"] == "PERTIMBANGAN_HUKUM",
                "confidence": 0.85 if matched_cat != "OTHER" else 0.55,
                "confidence_basis": f"Matched issue pattern: {matched_cat}",
                "source_evidence": [p],
            }
        )
    return results
