"""Tests for data classification controls, S0 synthetic labelling, and restricted release blocking."""

from __future__ import annotations

import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from validation.validate_dataset_registry import validate_dataset_records
from validation.validate_governance import validate_publication_gate
from validation.validate_schemas import EXAMPLES_DIR, load_json, load_yaml


def test_invalid_classification_rejected() -> None:
    ds = copy.deepcopy(load_yaml(EXAMPLES_DIR / "synthetic_dataset_record.yaml"))
    ds["classification"] = "PUBLIC_UNCHECKED"
    errors = validate_dataset_records([ds])
    assert any("Invalid classification" in e or "classification" in e for e in errors)


def test_restricted_dataset_accidentally_marked_released_blocked() -> None:
    ds = copy.deepcopy(load_yaml(EXAMPLES_DIR / "synthetic_dataset_record.yaml"))
    prov = load_json(EXAMPLES_DIR / "synthetic_provenance.json")
    app = copy.deepcopy(load_json(EXAMPLES_DIR / "synthetic_approval.json"))
    app["decision"] = "APPROVED"

    for tier in ("P1", "P2", "P3", "P4"):
        ds_tier = copy.deepcopy(ds)
        ds_tier["classification"] = tier
        ds_tier["publication_status"] = "RELEASED"
        errors = validate_publication_gate(
            ds_tier,
            {prov["provenance_id"]: prov},
            {app["approval_id"]: app},
        )
        assert any("Publication blocked" in e for e in errors), f"Tier {tier} should be blocked from RELEASED"


def test_synthetic_data_correctly_labelled() -> None:
    ds = load_yaml(EXAMPLES_DIR / "synthetic_dataset_record.yaml")
    jdg = load_json(EXAMPLES_DIR / "synthetic_judgment_metadata.json")
    assert ds["classification"] == "S0"
    assert jdg["classification"] == "S0"
    assert jdg.get("is_synthetic") is True
