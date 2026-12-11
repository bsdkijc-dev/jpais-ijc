"""Extracts operative judgment disposition and outcome category from AMAR_PUTUSAN."""

from __future__ import annotations

import re
from typing import Any


OUTCOME_RULES: list[tuple[str, re.Pattern[str]]] = [
    ("CLAIM_GRANTED_IN_PART", re.compile(r"\bmengabulkan\s+gugatan\s+.*sebagian\b", re.IGNORECASE)),
    ("CLAIM_GRANTED_IN_FULL", re.compile(r"\bmengabulkan\s+gugatan\s+.*seluruhnya\b", re.IGNORECASE)),
    ("CLAIM_REJECTED", re.compile(r"\bmenolak\s+(?:gugatan|permohonan)\b", re.IGNORECASE)),
    ("CLAIM_INADMISSIBLE", re.compile(r"\bmenyatakan\s+(?:gugatan|permohonan)\s+tidak\s+dapat\s+diterima\b", re.IGNORECASE)),
    ("CONVICTION", re.compile(r"\bterbukti\s+secara\s+sah\s+dan\s+meyakinkan\s+bersalah\b", re.IGNORECASE)),
    ("ACQUITTAL", re.compile(r"\bmembebaskan\s+terdakwa\b", re.IGNORECASE)),
    ("CASSATION_GRANTED", re.compile(r"\bmengabulkan\s+permohonan\s+kasasi\b", re.IGNORECASE)),
    ("CASSATION_REJECTED", re.compile(r"\bmenolak\s+permohonan\s+kasasi\b", re.IGNORECASE)),
]


def extract_dispositions(passages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for p in passages:
        if p["section_label"] != "AMAR_PUTUSAN":
            continue
        txt = p["source_text"]
        matched_outcome = None
        for cat, pat in OUTCOME_RULES:
            if pat.search(txt):
                matched_outcome = cat
                break
        if matched_outcome is None and re.search(r"\b(MENGADILI|MEMUTUSKAN|Menghukum|Biaya\s+perkara)\b", txt, re.IGNORECASE):
            matched_outcome = "OTHER_OUTCOME"
        if matched_outcome is None:
            continue

        results.append(
            {
                "annotation_type": "DISPOSITION",
                "semantic_category": "DISPOSITION",
                "outcome_category": matched_outcome,
                "label": matched_outcome,
                "description": f"Operative disposition ({matched_outcome}) from AMAR_PUTUSAN.",
                "main_disposition": txt,
                "confidence": 0.90 if matched_outcome != "OTHER_OUTCOME" else 0.70,
                "confidence_basis": f"Matched disposition cue in AMAR_PUTUSAN: {matched_outcome}",
                "source_evidence": [p],
            }
        )
    return results
