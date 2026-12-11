"""Extracts categorized facts (alleged, admitted, disputed, established, background, procedural, undetermined)."""

from __future__ import annotations

import re
from typing import Any


COURT_ESTABLISHED_RE = re.compile(
    r"\b(terbukti\s+bahwa|fakta\s+hukum\s+yang\s+terungkap|Majelis\s+Hakim\s+menetapkan|the\s+court\s+finds\s+as\s+a\s+fact)\b",
    re.IGNORECASE,
)
ADMITTED_RE = re.compile(r"\b(diakui\s+oleh|tidak\s+dibantah|admitted\s+by)\b", re.IGNORECASE)
DISPUTED_RE = re.compile(r"\b(dibantah\s+oleh|disengketakan|disputed\s+by)\b", re.IGNORECASE)
UNDETERMINED_RE = re.compile(r"\b(tidak\s+dipertimbangkan\s+lebih\s+lanjut|not\s+determined)\b", re.IGNORECASE)
ALLEGED_RE = re.compile(r"\b(mendalilkan|menyatakan\s+bahwa|alleges)\b", re.IGNORECASE)


def extract_facts(passages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for p in passages:
        txt = p["source_text"]
        sec = p["section_label"]
        if COURT_ESTABLISHED_RE.search(txt) and sec == "PERTIMBANGAN_HUKUM":
            results.append(
                {
                    "annotation_type": "COURT_FINDING",
                    "semantic_category": "COURT_FINDING",
                    "fact_category": "ESTABLISHED_FACT",
                    "label": "ESTABLISHED_FACT",
                    "description": "Factual finding expressly established by the court.",
                    "determined_by_court": True,
                    "confidence": 0.88,
                    "confidence_basis": "Express court finding cue inside PERTIMBANGAN_HUKUM",
                    "source_evidence": [p],
                }
            )
        elif ADMITTED_RE.search(txt):
            results.append(
                {
                    "annotation_type": "FACT_ANNOTATION",
                    "semantic_category": "FACT_ANNOTATION",
                    "fact_category": "ADMITTED_FACT",
                    "label": "ADMITTED_FACT",
                    "description": "Fact expressly noted as admitted or uncontested.",
                    "determined_by_court": False,
                    "confidence": 0.80,
                    "confidence_basis": "Admitted fact cue",
                    "source_evidence": [p],
                }
            )
        elif DISPUTED_RE.search(txt):
            results.append(
                {
                    "annotation_type": "FACT_ANNOTATION",
                    "semantic_category": "FACT_ANNOTATION",
                    "fact_category": "DISPUTED_FACT",
                    "label": "DISPUTED_FACT",
                    "description": "Fact expressly contested between the parties.",
                    "determined_by_court": False,
                    "confidence": 0.82,
                    "confidence_basis": "Disputed fact cue",
                    "source_evidence": [p],
                }
            )
        elif UNDETERMINED_RE.search(txt):
            results.append(
                {
                    "annotation_type": "FACT_ANNOTATION",
                    "semantic_category": "FACT_ANNOTATION",
                    "fact_category": "UNDETERMINED_FACT",
                    "label": "UNDETERMINED_FACT",
                    "description": "Fact left undetermined by the court.",
                    "determined_by_court": False,
                    "confidence": 0.72,
                    "confidence_basis": "Undetermined fact cue",
                    "source_evidence": [p],
                }
            )
        elif ALLEGED_RE.search(txt):
            results.append(
                {
                    "annotation_type": "FACT_ANNOTATION",
                    "semantic_category": "FACT_ANNOTATION",
                    "fact_category": "ALLEGED_FACT",
                    "label": "ALLEGED_FACT",
                    "description": "Fact alleged by a party (not established by the court).",
                    "determined_by_court": False,
                    "confidence": 0.84,
                    "confidence_basis": "Party allegation cue",
                    "source_evidence": [p],
                }
            )
    return results
