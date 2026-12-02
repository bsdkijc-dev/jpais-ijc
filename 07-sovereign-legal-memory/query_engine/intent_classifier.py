"""
Legal Query Intent Classifier covering the 10 core JPAIS-IJC retrieval categories.
"""
from __future__ import annotations

from typing import List


INTENT_RULES = [
    ("COMPARE_JUDGMENTS", ["bandingkan", "perbedaan", "compare", "berbeda", "kontras"]),
    ("TEMPORAL_HISTORICAL", ["berlaku", "tahun", "sejarah", "historis", "dicabut", "diubah", "effective", "historical", "sebelum", "setelah"]),
    ("CONFLICT_DETECTION", ["konflik", "bertentangan", "disputed", "berbeda pandangan", "conflict"]),
    ("PROVENANCE_PASSAGE", ["halaman", "pasal sumber", "kutipan", "passage", "provenance", "bukti sumber"]),
    ("GRAPH_RELATION", ["terkait", "hubungan", "terhubung", "related", "graph", "jejaring"]),
    ("EVIDENCE_CATEGORY", ["alat bukti", "bukti elektronik", "evidence", "laboratorium", "hash"]),
    ("PROVISION_CITATION", ["uu-", "perma-", "pp-", "pasal", "ketentuan", "provision"]),
    ("PRINCIPLE_EVOLUTION", ["perkembangan", "prinsip", "asas", "doktrin", "strict liability"]),
    ("ANNOTATION_SUMMARY", ["ringkas", "anotasi", "summary", "catatan penilai"]),
]


def classify_intent(query: str) -> str:
    q = query.lower()
    for intent, triggers in INTENT_RULES:
        if any(t in q for t in triggers):
            return intent
    return "ISSUE_SEARCH"


def detect_ambiguities(query: str, parsed: dict) -> List[str]:
    ambiguities: List[str] = []
    q = query.lower()
    if len(q.split()) <= 2:
        ambiguities.append("Query is very brief; multiple legal domains or procedural stages may apply.")
    if not parsed.get("target_date") and any(w in q for w in ["wanprestasi", "phk", "pesangon", "pengadaan"]):
        ambiguities.append("No decision date or legal period specified; both historical and current statutory regimes will be checked.")
    if not parsed.get("legal_domain"):
        ambiguities.append("Legal domain not explicitly constrained; searching across approved domains.")
    return ambiguities
