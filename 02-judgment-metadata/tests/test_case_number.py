"""Tests for case number normalisation and invalid case number format detection."""

from normalisation.normalise_case_numbers import normalise_case_number
from validation.validate_case_numbers import validate_record_case_numbers


def test_valid_case_number_normalisation():
    res = normalise_case_number("Nomor  123 / Pdt.G / 2024 / PN   Jkt.Pst ")
    assert res.is_valid_format
    assert res.normalised == "123/Pdt.G/2024/PN Jkt.Pst"
    assert res.original == "Nomor  123 / Pdt.G / 2024 / PN   Jkt.Pst "


def test_supreme_court_case_number_preserved():
    res = normalise_case_number("No. 1020 K/Pdt/2024")
    assert res.is_valid_format
    assert res.normalised == "1020 K/Pdt/2024"


def test_invalid_case_number_format():
    res = normalise_case_number("INVALID-CASE-XYZ")
    assert not res.is_valid_format
    assert res.normalised is None

    errors = validate_record_case_numbers({"case_information": {"case_number_original": "INVALID-CASE-XYZ"}})
    assert len(errors) == 1
    assert "Invalid case_number_original format" in errors[0]
