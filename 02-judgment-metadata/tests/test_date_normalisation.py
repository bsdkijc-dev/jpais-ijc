"""Tests for Indonesian date normalisation and ambiguous date detection."""

from normalisation.normalise_dates import normalise_date
from validation.validate_dates import validate_record_dates


def test_indonesian_date_normalisation():
    res = normalise_date("15 Agustus 2024")
    assert res.is_valid
    assert not res.is_ambiguous
    assert res.iso_date == "2024-08-15"

    res2 = normalise_date("3 Des 2023")
    assert res2.is_valid
    assert res2.iso_date == "2023-12-03"


def test_ambiguous_date_flagged():
    res = normalise_date("05/06/2024")
    assert not res.is_valid
    assert res.is_ambiguous
    assert res.iso_date is None

    errors = validate_record_dates({"decision_information": {"judgment_date": None, "judgment_date_original": "05/06/2024"}})
    assert any("Ambiguous" in e for e in errors)


def test_incomplete_date_not_guessed():
    res = normalise_date("Agustus 2024")
    assert not res.is_valid
    assert res.iso_date is None
