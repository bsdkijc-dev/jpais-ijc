"""Extracts party allegations and submissions while strictly separating them from court findings."""

from __future__ import annotations

import re
from typing import Any


ALLEGATION_CUES = re.compile(
    r"\b(Penggugat\s+mendalilkan|Pemohon\s+menyatakan|Tergugat\s+membantah|Penuntut\s+Umum\s+mendakwa|alleges|claims\s+that)\b",
    re.IGNORECASE,
)
SUBMISSION_CUES = re.compile(
    r"\b(Penggugat\s+memohon|Tergugat\s+memohon|Penasihat\s+Hukum\s+berpendapat|eksepsi|replik|duplik|submits\s+that)\b",
    re.IGNORECASE,
)


def extract_party_positions(passages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for p in passages:
        txt = p["source_text"]
        if SUBMISSION_CUES.search(txt):
            results.append(
                {
                    "annotation_type": "PARTY_SUBMISSION",
                    "semantic_category": "PARTY_SUBMISSION",
                    "label": "PARTY_SUBMISSION",
                    "description": f"Party legal submission or relief request in {p['section_label']}.",
                    "confidence": 0.84,
                    "confidence_basis": "Matched party submission/relief cue",
                    "source_evidence": [p],
                }
            )
        elif ALLEGATION_CUES.search(txt) or p["section_label"] == "DUDUK_PERKARA":
            if ALLEGATION_CUES.search(txt):
                results.append(
                    {
                        "annotation_type": "PARTY_ALLEGATION",
                        "semantic_category": "PARTY_ALLEGATION",
                        "label": "PARTY_ALLEGATION",
                        "description": f"Party factual allegation asserted in {p['section_label']} (not a court finding).",
                        "confidence": 0.86,
                        "confidence_basis": "Matched party allegation cue",
                        "source_evidence": [p],
                    }
                )
    return results
