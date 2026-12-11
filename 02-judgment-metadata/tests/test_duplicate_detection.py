"""Tests for duplicate source identifier, duplicate case candidate, fuzzy match ambiguity, and merge."""

import copy
import json
from pathlib import Path

import pytest

from matching.duplicate_review import DuplicateDecision, merge_duplicate_records
from matching.exact_match import find_exact_duplicates
from matching.fuzzy_match import find_fuzzy_duplicates

EXAMPLE_PATH = Path(__file__).resolve().parent.parent / "examples" / "synthetic_judgment_metadata.json"


def test_duplicate_source_identifier():
    a = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    b = copy.deepcopy(a)
    b["metadata_id"] = "META-SYNTH-0002"
    matches = find_exact_duplicates([a, b])
    assert any(m.match_type == "EXACT_SOURCE_IDENTIFIER" for m in matches)


def test_duplicate_case_candidate():
    a = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    b = copy.deepcopy(a)
    b["metadata_id"] = "META-SYNTH-0003"
    b["source_identifier"] = "SYNTHETIC-SRC-0003"
    b["source_document_id"] = "SYNTHETIC-DOC-0003"
    b["document_information"]["source_document_hash"] = "different_hash"
    matches = find_exact_duplicates([a, b])
    assert any(m.match_type == "EXACT_CASE_COURT_DATE" for m in matches)


def test_fuzzy_match_ambiguity_and_human_decision_required():
    a = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    b = copy.deepcopy(a)
    b["metadata_id"] = "META-SYNTH-0004"
    b["source_identifier"] = "SYNTHETIC-SRC-0004"
    b["source_document_id"] = "SYNTHETIC-DOC-0004"
    b["document_information"]["source_document_hash"] = "other_hash"
    b["document_information"]["document_title"] = "Putusan Sintetis Contoh 001 (Salinan)"
    b["case_information"]["case_number_normalised"] = "998/Pdt.G/2024/PN Jkt.Pst"

    fuzzy = find_fuzzy_duplicates([a, b])
    assert len(fuzzy) == 1
    assert fuzzy[0].is_ambiguous is True

    with pytest.raises(ValueError):
        merge_duplicate_records(
            a, b, DuplicateDecision(fuzzy[0], "MERGE", "", "", "2026-12-11T00:00:00Z")
        )

    merged = merge_duplicate_records(
        a, b, DuplicateDecision(fuzzy[0], "MERGE", "SENIOR_REVIEWER", "Confirmed same judgment", "2026-12-11T00:00:00Z")
    )
    assert len(merged["provenance"]["additional_source_references"]) == 1
    assert merged["provenance"]["additional_source_references"][0]["source_identifier"] == "SYNTHETIC-SRC-0004"
