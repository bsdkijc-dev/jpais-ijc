"""Controlled taxonomy normalisation for Indonesian case types."""

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from normalisation.normalise_text import normalise_whitespace

DEFAULT_CASE_TYPES_CSV = Path(__file__).resolve().parent.parent / "dictionaries" / "case_types.csv"


@dataclass(frozen=True)
class CaseTypeEntry:
    case_type_code: str
    canonical_name: str
    case_category: str
    jurisdiction: str
    aliases: List[str]


@dataclass(frozen=True)
class CaseTypeNormalisationResult:
    original: Optional[str]
    normalised: str
    case_type_code: str
    case_category: str
    is_mapped: bool
    notes: str


def load_case_type_dictionary(csv_path: Path = DEFAULT_CASE_TYPES_CSV) -> List[CaseTypeEntry]:
    entries: List[CaseTypeEntry] = []
    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            aliases = [a.strip() for a in (row.get("aliases") or "").split("|") if a.strip()]
            entries.append(
                CaseTypeEntry(
                    case_type_code=row["case_type_code"].strip(),
                    canonical_name=row["canonical_name"].strip(),
                    case_category=row["case_category"].strip(),
                    jurisdiction=row["jurisdiction"].strip(),
                    aliases=aliases,
                )
            )
    return entries


def normalise_case_type(
    raw: Optional[str],
    dictionary: Optional[List[CaseTypeEntry]] = None,
) -> CaseTypeNormalisationResult:
    """
    Preserve source terminology and map to controlled taxonomy only when matched.
    Keep unknown categories as 'UNMAPPED'.
    """
    if raw is None:
        return CaseTypeNormalisationResult(None, "UNMAPPED", "UNMAPPED", "UNMAPPED", False, "Input is None")

    cleaned = normalise_whitespace(raw)
    if not cleaned:
        return CaseTypeNormalisationResult(raw, "UNMAPPED", "UNMAPPED", "UNMAPPED", False, "Empty case type")

    entries = dictionary if dictionary is not None else load_case_type_dictionary()
    lookup: Dict[str, CaseTypeEntry] = {}
    for entry in entries:
        if entry.case_type_code == "UNMAPPED":
            continue
        lookup[entry.canonical_name.lower()] = entry
        lookup[entry.case_type_code.lower()] = entry
        for alias in entry.aliases:
            lookup[alias.lower()] = entry

    matched = lookup.get(cleaned.lower())
    if matched:
        return CaseTypeNormalisationResult(
            original=raw,
            normalised=matched.canonical_name,
            case_type_code=matched.case_type_code,
            case_category=matched.case_category,
            is_mapped=True,
            notes=f"Mapped to {matched.case_type_code}",
        )

    return CaseTypeNormalisationResult(
        original=raw,
        normalised="UNMAPPED",
        case_type_code="UNMAPPED",
        case_category="UNMAPPED",
        is_mapped=False,
        notes="Unknown case type kept as UNMAPPED; requires human review",
    )
