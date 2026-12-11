"""Extracts statutory and precedent references, distinguishing APPLIED vs MENTIONED_ONLY."""

from __future__ import annotations

import re
from typing import Any


STATUTE_RE = re.compile(
    r"(Pasal\s+\d+(?:\s+ayat\s*\(\d+\))?\s+(?:KUHPerdata|KUHP|KUHAP|UU\s+No\.\s*\d+\s+Tahun\s+\d{4}|UUD\s+1945|KHI))",
    re.IGNORECASE,
)
PRECEDENT_RE = re.compile(
    r"(Putusan\s+(?:Mahkamah\s+Agung|MK|MA)\s+Nomor\s+[A-Za-z0-9./-]+)",
    re.IGNORECASE,
)


def extract_legal_references(passages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for p in passages:
        txt = p["source_text"]
        in_reasoning = p["section_label"] == "PERTIMBANGAN_HUKUM"

        for m in STATUTE_RE.finditer(txt):
            citation = m.group(1)
            relied_upon = bool(
                in_reasoning and re.search(r"\b(berdasarkan|menerapkan|memenuhi\s+unsur|sebagaimana\s+diatur)\b", txt, re.IGNORECASE)
            )
            role = "APPLIED" if relied_upon else "MENTIONED_ONLY"
            results.append(
                {
                    "annotation_type": "LEGAL_RULE",
                    "semantic_category": "LEGAL_RULE",
                    "legislation_name": citation,
                    "court_relied_upon": relied_upon,
                    "citation_role": role,
                    "label": citation,
                    "description": f"Statutory reference '{citation}' ({role}).",
                    "confidence": 0.90 if relied_upon else 0.78,
                    "confidence_basis": f"Regex match in {p['section_label']}; role={role}",
                    "source_evidence": [p],
                }
            )

        for m in PRECEDENT_RE.finditer(txt):
            prec = m.group(1)
            results.append(
                {
                    "annotation_type": "PRECEDENT_REFERENCE",
                    "semantic_category": "PRECEDENT_REFERENCE",
                    "precedent_citation": prec,
                    "court_relied_upon": in_reasoning,
                    "label": prec,
                    "description": f"Precedent reference '{prec}' in {p['section_label']}.",
                    "confidence": 0.85,
                    "confidence_basis": f"Precedent pattern match in {p['section_label']}",
                    "source_evidence": [p],
                }
            )
    return results
