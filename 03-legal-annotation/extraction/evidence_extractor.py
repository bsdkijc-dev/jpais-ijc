"""Extracts evidentiary material without inferring admission or judicial reliance."""

from __future__ import annotations

import re
from typing import Any


DOC_EVIDENCE_RE = re.compile(r"\b(Bukti\s+[PT]-\d+|alat\s+bukti\s+surat|akta\s+otentik|fotokopi\s+perjanjian)\b", re.IGNORECASE)
WITNESS_RE = re.compile(r"\b(keterangan\s+saksi|saksi\s+[A-Z][a-z]+|witness\s+testimony)\b", re.IGNORECASE)
EXPERT_RE = re.compile(r"\b(keterangan\s+ahli|saksi\s+ahli|expert\s+testimony)\b", re.IGNORECASE)
ELECTRONIC_RE = re.compile(r"\b(bukti\s+elektronik|rekaman\s+elektronik|surat\s+elektronik|email)\b", re.IGNORECASE)

ADMITTED_TREATMENT_RE = re.compile(r"\b(dapat\s+diterima\s+sebagai\s+alat\s+bukti|sah\s+menurut\s+hukum|admitted)\b", re.IGNORECASE)
REJECTED_TREATMENT_RE = re.compile(r"\b(dikesampingkan|tidak\s+dapat\s+diterima|rejected)\b", re.IGNORECASE)
CONSIDERED_TREATMENT_RE = re.compile(r"\b(dipertimbangkan|Majelis\s+Hakim\s+menilai)\b", re.IGNORECASE)


def extract_evidence(passages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for p in passages:
        txt = p["source_text"]
        ev_type = None
        if EXPERT_RE.search(txt):
            ev_type = "EXPERT_TESTIMONY"
        elif WITNESS_RE.search(txt):
            ev_type = "WITNESS_TESTIMONY"
        elif ELECTRONIC_RE.search(txt):
            ev_type = "ELECTRONIC_EVIDENCE"
        elif DOC_EVIDENCE_RE.search(txt):
            ev_type = "DOCUMENTARY_EVIDENCE"

        if not ev_type:
            continue

        if REJECTED_TREATMENT_RE.search(txt):
            treatment = "REJECTED"
        elif ADMITTED_TREATMENT_RE.search(txt):
            treatment = "ADMITTED"
        elif CONSIDERED_TREATMENT_RE.search(txt) and p["section_label"] == "PERTIMBANGAN_HUKUM":
            treatment = "CONSIDERED"
        else:
            treatment = "NOT_ASSESSED"

        results.append(
            {
                "annotation_type": "EVIDENTIARY_MATERIAL",
                "semantic_category": "EVIDENTIARY_MATERIAL",
                "evidence_type": ev_type,
                "judicial_treatment": treatment,
                "label": ev_type,
                "description": f"{ev_type} referenced in {p['section_label']} (treatment: {treatment}).",
                "confidence": 0.85 if treatment != "NOT_ASSESSED" else 0.72,
                "confidence_basis": f"Matched {ev_type} cue; judicial_treatment={treatment}",
                "source_evidence": [p],
            }
        )
    return results
