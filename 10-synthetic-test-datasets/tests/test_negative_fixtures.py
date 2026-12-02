"""70 automated tests covering all 35 adversarial negative fixtures in STRICT and EXPERIMENT modes."""

import json
from pathlib import Path
import sys
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core import ConfigurationManager, SeedManager
from src.generators import EconomicJusticeFactory
from src.generators.negative_fixture_factory import NegativeFixtureFactory, SCENARIO_DEFINITIONS
from src.validators import S0Validator


def _build_fixtures():
    cfg = ConfigurationManager(ROOT)
    clean = EconomicJusticeFactory(SeedManager(20261202), cfg.raw["economic_justice_tracks"]).generate_all_domains(10)
    manifest = json.loads((ROOT / "datasets" / "micro" / "manifest.json").read_text(encoding="utf-8"))
    return NegativeFixtureFactory().generate_35_fixtures(clean, manifest)


FIXTURES = _build_fixtures()
VALIDATOR = S0Validator(ROOT / "schemas")


@pytest.mark.parametrize("fixture", FIXTURES, ids=[f["scenario_code"] for f in FIXTURES])
def test_negative_fixture_fails_strict_mode(fixture):
    report = VALIDATOR.validate_fixture(fixture, mode="STRICT")
    assert report.passed is False, f"{fixture['scenario_code']} unexpectedly passed STRICT mode"
    codes = {e["code"] for e in report.errors}
    assert len(codes) >= 1


@pytest.mark.parametrize("fixture", FIXTURES, ids=[f["scenario_code"] for f in FIXTURES])
def test_negative_fixture_allowed_in_experiment_mode(fixture):
    assert fixture["classification"] == "S0_NEGATIVE_FIXTURE"
    report = VALIDATOR.validate_fixture(fixture, mode="EXPERIMENT")
    assert report.passed is True
