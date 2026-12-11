"""Tests for court name normalisation (unknown & historical courts) and case type normalisation."""

from normalisation.normalise_case_types import normalise_case_type
from normalisation.normalise_court_names import normalise_court_name


def test_unknown_court_name():
    res = normalise_court_name("Pengadilan Fiktif Nusantara")
    assert not res.is_mapped
    assert res.normalised_name is None
    assert res.court_level == "UNMAPPED"
    assert res.original == "Pengadilan Fiktif Nusantara"


def test_historical_court_name():
    res = normalise_court_name("Landraad te Batavia")
    assert res.is_mapped
    assert res.is_historical is True
    assert res.normalised_name == "Landraad Batavia"
    assert res.jurisdiction == "HISTORICAL_COLONIAL"


def test_unknown_case_type():
    res = normalise_case_type("Perkara Adat Khusus X")
    assert not res.is_mapped
    assert res.normalised == "UNMAPPED"
    assert res.case_type_code == "UNMAPPED"
    assert res.original == "Perkara Adat Khusus X"
