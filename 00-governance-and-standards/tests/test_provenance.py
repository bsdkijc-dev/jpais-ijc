"""Tests for provenance validation and lineage reference integrity."""

from __future__ import annotations

import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from validation.validate_provenance import validate_provenance_records
from validation.validate_schemas import EXAMPLES_DIR, load_json, load_yaml


def test_valid_provenance_passes() -> None:
    prov = load_json(EXAMPLES_DIR / "synthetic_provenance.json")
    ds = load_yaml(EXAMPLES_DIR / "synthetic_dataset_record.yaml")
    jdg = load_json(EXAMPLES_DIR / "synthetic_judgment_metadata.json")
    ann = load_json(EXAMPLES_DIR / "synthetic_annotation.json")
    errors = validate_provenance_records([prov], [ds, jdg, ann])
    assert errors == []


def test_missing_provenance_rejected() -> None:
    prov = load_json(EXAMPLES_DIR / "synthetic_provenance.json")
    ds = copy.deepcopy(load_yaml(EXAMPLES_DIR / "synthetic_dataset_record.yaml"))
    ds["provenance_reference"] = ""
    errors = validate_provenance_records([prov], [ds])
    assert any("Missing provenance_reference" in e for e in errors)


def test_unresolved_provenance_rejected() -> None:
    prov = load_json(EXAMPLES_DIR / "synthetic_provenance.json")
    ds = copy.deepcopy(load_yaml(EXAMPLES_DIR / "synthetic_dataset_record.yaml"))
    ds["provenance_reference"] = "PROV-DOES-NOT-EXIST"
    errors = validate_provenance_records([prov], [ds])
    assert any("Unresolved provenance_reference" in e for e in errors)
