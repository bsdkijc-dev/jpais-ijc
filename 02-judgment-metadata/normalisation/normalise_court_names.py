"""Controlled dictionary-based court name normalisation."""

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from normalisation.normalise_text import normalise_whitespace

DEFAULT_COURTS_CSV = Path(__file__).resolve().parent.parent / "dictionaries" / "courts.csv"


@dataclass(frozen=True)
class CourtEntry:
    court_code: str
    canonical_name: str
    court_level: str
    jurisdiction: str
    location: Optional[str]
    aliases: List[str]
    is_historical: bool
    active_from: Optional[str]
    active_to: Optional[str]


@dataclass(frozen=True)
class CourtNormalisationResult:
    original: Optional[str]
    normalised_name: Optional[str]
    court_code: Optional[str]
    court_level: str
    jurisdiction: str
    is_historical: bool
    mapping_evidence: str
    is_mapped: bool


def load_court_dictionary(csv_path: Path = DEFAULT_COURTS_CSV) -> List[CourtEntry]:
    entries: List[CourtEntry] = []
    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            aliases = [a.strip() for a in (row.get("aliases") or "").split("|") if a.strip()]
            entries.append(
                CourtEntry(
                    court_code=row["court_code"].strip(),
                    canonical_name=row["canonical_name"].strip(),
                    court_level=row["court_level"].strip(),
                    jurisdiction=row["jurisdiction"].strip(),
                    location=row.get("location") or None,
                    aliases=aliases,
                    is_historical=row.get("is_historical", "false").lower() == "true",
                    active_from=row.get("active_from") or None,
                    active_to=row.get("active_to") or None,
                )
            )
    return entries


def normalise_court_name(
    raw: Optional[str],
    dictionary: Optional[List[CourtEntry]] = None,
) -> CourtNormalisationResult:
    """
    Map raw court name to canonical dictionary only when verified.
    Maintains historical court names separately via is_historical flag.
    """
    if raw is None:
        return CourtNormalisationResult(None, None, None, "UNMAPPED", "UNMAPPED", False, "Input is None", False)

    cleaned = normalise_whitespace(raw)
    if not cleaned:
        return CourtNormalisationResult(raw, None, None, "UNMAPPED", "UNMAPPED", False, "Empty court name", False)

    entries = dictionary if dictionary is not None else load_court_dictionary()
    lookup: Dict[str, tuple[CourtEntry, str]] = {}
    for entry in entries:
        lookup[entry.canonical_name.lower()] = (entry, f"Exact canonical match ({entry.court_code})")
        for alias in entry.aliases:
            lookup[alias.lower()] = (entry, f"Dictionary alias match '{alias}' -> {entry.court_code}")

    match = lookup.get(cleaned.lower())
    if match:
        entry, evidence = match
        return CourtNormalisationResult(
            original=raw,
            normalised_name=entry.canonical_name,
            court_code=entry.court_code,
            court_level=entry.court_level,
            jurisdiction=entry.jurisdiction,
            is_historical=entry.is_historical,
            mapping_evidence=evidence,
            is_mapped=True,
        )

    return CourtNormalisationResult(
        original=raw,
        normalised_name=None,
        court_code=None,
        court_level="UNMAPPED",
        jurisdiction="UNMAPPED",
        is_historical=False,
        mapping_evidence="No verified match in courts.csv; kept UNMAPPED",
        is_mapped=False,
    )
