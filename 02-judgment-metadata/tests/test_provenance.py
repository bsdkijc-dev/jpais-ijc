"""Tests for missing source URL, missing source hash, missing field provenance, and confidence scoring."""

import json
from pathlib import Path

import pytest

from services.confidence_service import classify_confidence_band
from validation.validate_sources import validate_record_sources

EXAMPLE_PATH = Path(__file__).resolve().parent.parent / "examples" / "synthetic_judgment_metadata.json"


def test_missing_source_url():
    rec = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    rec["provenance"]["source_url"] = None
    errs = validate_record_sources(rec)
    assert "Missing provenance.source_url" in errs


def test_missing_source_hash():
    rec = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    rec["provenance"]["source_hash"] = None
    errs = validate_record_sources(rec)
    assert "Missing provenance.source_hash" in errs


def test_missing_field_provenance():
    rec = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
    rec["field_provenance"] = []
    errs = validate_record_sources(rec)
    assert "Missing field_provenance entries" in errs


def test_confidence_scoring():
    c = classify_confidence_band(1.0, "Exact deterministic regex match")
    assert c.band_label == "0.95-1.00"
    assert c.is_human_verified is False

    c_low = classify_confidence_band(0.25, "No reliable anchor found")
    assert c_low.band_label == "0.00-0.29"

    with pytest.raises(ValueError):
        classify_confidence_band(0.9, "")
