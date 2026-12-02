"""
Legal Query Parser: extracts domain, court, case type, provision citations, and dates.
"""
from __future__ import annotations

import re
from typing import Any, Dict, Optional

DOMAIN_MAP = {
    "PERDATA": ["wanprestasi", "kontrak", "ganti rugi", "perdata", "pmh", "perbuatan melawan hukum", "force majeure"],
    "LINGKUNGAN": ["lingkungan", "limbah", "pencemaran", "ekosistem", "strict liability"],
    "TUN": ["tata usaha negara", "ptun", "ktun", "izin", "pencabutan izin"],
    "KETENAGAKERJAAN": ["phk", "pesangon", "pekerja", "hubungan industrial", "ketenagakerjaan", "bipartit"],
    "PIDANA": ["pidana", "kuhp", "penuntutan"],
}

COURT_MAP = {
    "PN-JKT-PST": ["pn jakarta pusat", "pn-jkt-pst"],
    "PT-BDG": ["pt bandung", "pt-bdg"],
    "PN-SBY": ["pn surabaya", "pn-sby"],
    "PTUN-JKT": ["ptun jakarta", "ptun-jkt"],
    "PHI-JKT": ["phi jakarta", "phi-jkt"],
    "MA-RI": ["mahkamah agung", "ma ri", "ma-ri", "kasasi"],
}


def parse_query(query: str) -> Dict[str, Any]:
    q = query.lower()

    legal_domain: Optional[str] = None
    for domain, kws in DOMAIN_MAP.items():
        if any(k in q for k in kws):
            legal_domain = domain
            break

    court_id: Optional[str] = None
    for cid, kws in COURT_MAP.items():
        if any(k in q for k in kws):
            court_id = cid
            break

    provisions = re.findall(r"(?:uu|pp|perma)-[a-z0-9\-]+(?:\s+pasal\s+\d+)?", q, flags=re.IGNORECASE)
    year_match = re.search(r"\b(19\d{2}|20\d{2})\b", q)
    iso_date_match = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", q)

    target_date: Optional[str] = None
    if iso_date_match:
        target_date = iso_date_match.group(1)
    elif year_match:
        target_date = f"{year_match.group(1)}-06-30"

    return {
        "legal_domain": legal_domain,
        "court_id": court_id,
        "provisions": [p.upper() for p in provisions],
        "target_date": target_date,
        "year": int(year_match.group(1)) if year_match else None,
        "requests_comparison": any(w in q for w in ["bandingkan", "perbedaan", "compare", "berbeda"]),
        "requests_graph": any(w in q for w in ["terkait", "hubungan", "graph", "related"]),
        "language": "en" if any(w in q for w in ["breach", "contract", "evidence", "compare"]) else "id",
    }
