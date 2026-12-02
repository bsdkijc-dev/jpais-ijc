"""Tests for temporal legal validity and historical amendment chains."""

from src.temporal_manager import (
    get_provisions_effective_on,
    get_temporal_chains,
    is_effective_on_date,
    validate_temporal_interval,
)


def test_historical_provision_validity_2018(mvp_backend):
    active_2018 = {p.node_id for p in get_provisions_effective_on(mvp_backend, "2018-06-15")}
    assert "SYN-PROV-01-V1" in active_2018
    assert "SYN-PROV-01-V2" not in active_2018


def test_updated_provision_validity_2023(mvp_backend):
    active_2023 = {p.node_id for p in get_provisions_effective_on(mvp_backend, "2023-03-10")}
    assert "SYN-PROV-01-V2" in active_2023
    assert "SYN-PROV-01-V1" not in active_2023


def test_temporal_amendment_and_replacement_chains(mvp_backend):
    chains = get_temporal_chains(mvp_backend)
    types = {r.relationship_type for r in chains}
    assert "AMENDS" in types
    assert "REPLACES" in types


def test_temporal_interval_validation():
    assert validate_temporal_interval("2020-01-01", "2022-01-01") is True
    assert validate_temporal_interval("2023-01-01", "2020-01-01") is False
    assert is_effective_on_date("2022-01-01", None, "2025-01-01") is True
