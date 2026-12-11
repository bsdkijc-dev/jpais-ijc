#!/usr/bin/env python3
"""Validate JPAIS-IJC dataset registrations, uniqueness, classifications, and version consistency."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from typing import Any

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from validation.validate_schemas import (
    BASE_DIR,
    EXAMPLES_DIR,
    append_audit_record,
    load_json,
    load_yaml,
    validate_record_against_schema,
)

VALID_CLASSIFICATIONS = {"P0", "P1", "P2", "P3", "P4", "S0"}


def check_unique_ids(records: list[dict[str, Any]], id_field: str) -> list[str]:
    seen: set[str] = set()
    duplicates: list[str] = []
    for rec in records:
        val = rec.get(id_field)
        if not val:
            duplicates.append(f"Missing identifier field '{id_field}'")
        elif val in seen:
            duplicates.append(f"Duplicate {id_field}: {val}")
        else:
            seen.add(val)
    return duplicates


def validate_dataset_records(
    datasets: list[dict[str, Any]],
    version_register_path: Path | None = None,
) -> list[str]:
    errors: list[str] = []
    errors.extend(check_unique_ids(datasets, "dataset_id"))

    version_map: dict[str, str] = {}
    if version_register_path and version_register_path.exists():
        with version_register_path.open("r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row.get("object_type") == "DATASET":
                    version_map[row["object_id"]] = row["current_version"]

    for ds in datasets:
        ds_id = ds.get("dataset_id", "<UNKNOWN>")
        schema_errs = validate_record_against_schema(ds, "dataset.schema.json")
        for err in schema_errs:
            errors.append(f"[{ds_id}] Schema error: {err}")

        cls = ds.get("classification")
        if cls not in VALID_CLASSIFICATIONS:
            errors.append(f"[{ds_id}] Invalid classification: {cls}")

        if not ds.get("source") or not ds.get("source_url"):
            errors.append(f"[{ds_id}] Missing dataset source or source_url")

        if ds_id in version_map and ds.get("version") != version_map[ds_id]:
            errors.append(
                f"[{ds_id}] Version mismatch: dataset={ds.get('version')} vs VERSION_REGISTER.csv={version_map[ds_id]}"
            )

    return errors


def validate_judgment_records(judgments: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    errors.extend(check_unique_ids(judgments, "judgment_id"))
    for j in judgments:
        j_id = j.get("judgment_id", "<UNKNOWN>")
        for err in validate_record_against_schema(j, "judgment_metadata.schema.json"):
            errors.append(f"[{j_id}] Schema error: {err}")
    return errors


def main() -> int:
    ds_example = load_yaml(EXAMPLES_DIR / "synthetic_dataset_record.yaml")
    jdg_example = load_json(EXAMPLES_DIR / "synthetic_judgment_metadata.json")

    errors = []
    errors.extend(validate_dataset_records([ds_example], BASE_DIR / "VERSION_REGISTER.csv"))
    errors.extend(validate_judgment_records([jdg_example]))

    passed = len(errors) == 0
    append_audit_record(
        "validate_dataset_registry",
        "PASS" if passed else "FAIL",
        {"error_count": len(errors), "errors": errors},
    )
    if passed:
        print("PASS: Dataset registry and judgment metadata checks passed.")
        return 0
    print("FAIL: Dataset registry errors:", file=sys.stderr)
    for err in errors:
        print(f"  - {err}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
