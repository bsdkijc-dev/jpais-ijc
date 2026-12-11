"""Extracts structured judicial reasoning and judicial considerations from PERTIMBANGAN_HUKUM."""

from __future__ import annotations

import re
from typing import Any


REASONING_CUE_RE = re.compile(
    r"\b(Menimbang,\s*bahwa\s+Majelis\s+Hakim|Menimbang,\s*bahwa\s+berdasarkan|Majelis\s+Hakim\s+berpendapat)\b",
    re.IGNORECASE,
)


def classify_reasoning_type(text: str) -> str:
    if re.search(r"\b(Pasal|Undang-Undang|KUHPerdata|KUHP)\b", text, re.IGNORECASE):
        return "STATUTORY_APPLICATION"
    if re.search(r"\b(alat\s+bukti|saksi|Bukti\s+[PT]-\d+)\b", text, re.IGNORECASE):
        return "EVIDENTIARY_EVALUATION"
    if re.search(r"\b(fakta\s+hukum|terbukti)\b", text, re.IGNORECASE):
        return "FACTUAL_DETERMINATION"
    if re.search(r"\b(proporsionalitas|kemanfaatan|keadilan)\b", text, re.IGNORECASE):
        return "PROPORTIONALITY_BALANCING"
    return "DOCTRINAL_INTERPRETATION"


def extract_reasoning(passages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for p in passages:
        if p["section_label"] != "PERTIMBANGAN_HUKUM":
            continue
        txt = p["source_text"]
        if not REASONING_CUE_RE.search(txt):
            continue
        rtype = classify_reasoning_type(txt)
        results.append(
            {
                "annotation_type": "JUDICIAL_REASONING",
                "semantic_category": "JUDICIAL_REASONING",
                "reasoning_type": rtype,
                "label": rtype,
                "description": f"Judicial reasoning ({rtype}) extracted from PERTIMBANGAN_HUKUM.",
                "courts_reasoning": txt,
                "confidence": 0.87,
                "confidence_basis": f"Judicial reasoning cue in PERTIMBANGAN_HUKUM; type={rtype}",
                "source_evidence": [p],
            }
        )
    return results
