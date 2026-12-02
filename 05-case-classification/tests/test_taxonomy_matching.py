"""Tests for taxonomy resolution, synonyms, hierarchy, related concepts, and versioning."""

from __future__ import annotations

from src.taxonomy_resolver import TaxonomyResolver


def test_11_taxonomy_exact_resolution():
    tax = TaxonomyResolver()
    m = tax.resolve("TAX-DOM-CRIMINAL")
    assert m is not None
    assert m.match_type == "EXACT_ID"
    assert m.label == "Criminal Law"


def test_12_synonym_handling():
    tax = TaxonomyResolver()
    m = tax.resolve("cidera janji", dimension="legal_issue")
    assert m is not None
    assert m.concept_id == "TAX-ISS-BREACH-OF-CONTRACT"
    assert m.match_type == "SYNONYM"


def test_14_hierarchical_classification_parent_lookup():
    tax = TaxonomyResolver()
    parent = tax.get_parent("TAX-ISS-CORRUPTION-STATE-LOSS")
    assert parent is not None
    assert parent["concept_id"] == "TAX-DOM-CRIMINAL"


def test_related_concepts_not_treated_as_equivalent():
    tax = TaxonomyResolver()
    related = tax.get_related_suggestions("TAX-DOM-CIVIL")
    assert any(r["relationship"] == "RELATED_NOT_EQUIVALENT" for r in related)


def test_22_taxonomy_versioning():
    tax = TaxonomyResolver()
    assert tax.get_taxonomy_version("legal_domain") == "0.1.0-compat"
    assert tax.using_compatibility_stub is True
