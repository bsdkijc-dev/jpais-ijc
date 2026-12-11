"""Fuzzy duplicate detection for titles and selected metadata fields."""

from difflib import SequenceMatcher
from typing import Any, Dict, List

from matching.exact_match import DuplicateMatch


def _ratio(s1: str, s2: str) -> float:
    return SequenceMatcher(None, s1.lower().strip(), s2.lower().strip()).ratio()


def find_fuzzy_duplicates(
    records: List[Dict[str, Any]],
    title_threshold: float = 0.82,
    composite_threshold: float = 0.80,
) -> List[DuplicateMatch]:
    """Detect fuzzy duplicate candidates. All fuzzy matches are flagged is_ambiguous=True."""
    matches: List[DuplicateMatch] = []
    n = len(records)
    for i in range(n):
        for j in range(i + 1, n):
            a, b = records[i], records[j]
            aid, bid = a["metadata_id"], b["metadata_id"]

            atitle = a.get("document_information", {}).get("document_title") or ""
            btitle = b.get("document_information", {}).get("document_title") or ""
            if atitle and btitle:
                sim = _ratio(atitle, btitle)
                if sim >= title_threshold:
                    matches.append(DuplicateMatch(
                        aid, bid, "FUZZY_TITLE_MATCH", round(sim, 4), True,
                        f"Title similarity {sim:.2f}: '{atitle}' vs '{btitle}'",
                    ))
                    continue

            # Composite similarity on case_number_original + court_name_original + judgment_date
            acase = a.get("case_information", {}).get("case_number_original") or ""
            bcase = b.get("case_information", {}).get("case_number_original") or ""
            acourt = a.get("court_information", {}).get("court_name_original") or ""
            bcourt = b.get("court_information", {}).get("court_name_original") or ""
            if acase and bcase and acourt and bcourt:
                comp = 0.6 * _ratio(acase, bcase) + 0.4 * _ratio(acourt, bcourt)
                if comp >= composite_threshold:
                    matches.append(DuplicateMatch(
                        aid, bid, "FUZZY_FIELD_SIMILARITY", round(comp, 4), True,
                        f"Composite similarity {comp:.2f} on case_number_original and court_name_original",
                    ))
    return matches
