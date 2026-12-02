"""
Indonesian & English Legal Query Normaliser.
Normalizes whitespace, case, and Indonesian legal abbreviations while preserving exact statutory citations.
"""
from __future__ import annotations

import re
from typing import Dict, List

INDONESIAN_LEGAL_SYNONYMS: Dict[str, str] = {
    "pmh": "perbuatan melawan hukum",
    "phk": "pemutusan hubungan kerja",
    "ktun": "keputusan tata usaha negara",
    "kuhper": "kitab undang-undang hukum perdata",
    "kuhperdata": "kitab undang-undang hukum perdata",
    "kuhp": "kitab undang-undang hukum pidana",
    "pn": "pengadilan negeri",
    "pt": "pengadilan tinggi",
    "ma": "mahkamah agung",
    "mk": "mahkamah konstitusi",
    "ptun": "pengadilan tata usaha negara",
    "phi": "pengadilan hubungan industrial",
    "tte": "tanda tangan elektronik",
    "breach of contract": "wanprestasi kontrak",
    "unlawful act": "perbuatan melawan hukum",
    "electronic evidence": "alat bukti elektronik",
}

INDONESIAN_STOPWORDS = {
    "yang", "dan", "di", "ke", "dari", "pada", "untuk", "dengan", "atau",
    "dalam", "adalah", "tentang", "mengenai", "atas", "oleh", "sebagai",
}


def normalize_query(query: str) -> Dict[str, object]:
    raw = query.strip()
    lowered = re.sub(r"\s+", " ", raw.lower())
    tokens = re.findall(r"[a-z0-9\-]+", lowered)
    expanded_terms: List[str] = []
    for tok in tokens:
        if tok in INDONESIAN_LEGAL_SYNONYMS:
            expanded_terms.append(INDONESIAN_LEGAL_SYNONYMS[tok])
        elif tok not in INDONESIAN_STOPWORDS:
            expanded_terms.append(tok)

    # Preserve multi-word English phrases
    for phrase, replacement in INDONESIAN_LEGAL_SYNONYMS.items():
        if " " in phrase and phrase in lowered:
            expanded_terms.append(replacement)

    normalized_text = " ".join(dict.fromkeys(expanded_terms)) if expanded_terms else lowered
    return {
        "raw_query": raw,
        "lowered_query": lowered,
        "normalized_query": normalized_text,
        "keywords": [t for t in tokens if t not in INDONESIAN_STOPWORDS],
    }
