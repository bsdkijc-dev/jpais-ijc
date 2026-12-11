"""Exact duplicate detection across judgment metadata records."""

from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass(frozen=True)
class DuplicateMatch:
    record_a_id: str
    record_b_id: str
    match_type: str
    confidence: float
    is_ambiguous: bool
    evidence: str


def find_exact_duplicates(records: List[Dict[str, Any]]) -> List[DuplicateMatch]:
    """
    Detect exact duplicate candidates based on:
    1. Exact source_identifier
    2. Exact case_number_normalised + court_name_normalised
    3. Exact case_number_normalised + court_name_normalised + judgment_date
    4. Exact source_document_hash
    """
    matches: List[DuplicateMatch] = []
    n = len(records)
    for i in range(n):
        for j in range(i + 1, n):
            a, b = records[i], records[j]
            aid, bid = a["metadata_id"], b["metadata_id"]

            if a.get("source_identifier") and a["source_identifier"] == b.get("source_identifier"):
                matches.append(DuplicateMatch(
                    aid, bid, "EXACT_SOURCE_IDENTIFIER", 1.0, False,
                    f"Matching source_identifier: {a['source_identifier']}",
                ))
                continue

            ahash = a.get("document_information", {}).get("source_document_hash")
            bhash = b.get("document_information", {}).get("source_document_hash")
            if ahash and ahash == bhash:
                matches.append(DuplicateMatch(
                    aid, bid, "EXACT_SOURCE_DOCUMENT_HASH", 1.0, False,
                    f"Matching source_document_hash: {ahash}",
                ))
                continue

            acase = a.get("case_information", {}).get("case_number_normalised")
            bcase = b.get("case_information", {}).get("case_number_normalised")
            acourt = a.get("court_information", {}).get("court_name_normalised")
            bcourt = b.get("court_information", {}).get("court_name_normalised")
            adate = a.get("decision_information", {}).get("judgment_date")
            bdate = b.get("decision_information", {}).get("judgment_date")

            if acase and acourt and acase == bcase and acourt == bcourt:
                if adate and bdate and adate == bdate:
                    matches.append(DuplicateMatch(
                        aid, bid, "EXACT_CASE_COURT_DATE", 0.98, False,
                        f"Matching case={acase}, court={acourt}, date={adate}",
                    ))
                else:
                    matches.append(DuplicateMatch(
                        aid, bid, "EXACT_CASE_COURT", 0.85, True,
                        f"Matching case={acase}, court={acourt} (dates differ or missing: {adate} vs {bdate})",
                    ))
    return matches
