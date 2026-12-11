#!/usr/bin/env python3
"""Validate JPAIS-IJC provenance records and cross-object provenance references."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from validation.validate_schemas import (
    EXAMPLES_DIR,
    append_audit_record,
    load_json,
    load_yaml,
    validate_record_against_schema,
)

SHA256_RE = re.compile(r"^[a-f0-9]{64}$")


def validate_provenance_records(
    provenance_records: list[dict[str, Any]],
    referencing_objects: list[dict[str, Any]] | None = None,
) -> list[str]:
    errors: list[str] = []
    prov_ids: set[str] = set()

    for prov in provenance_records:
        p_id = prov.get("provenance_id", "<UNKNOWN>")
        if p_id in prov_ids:
            errors.append(f"Duplicate provenance_id: {p_id}")
        prov_ids.add(p_id)

        for err in validate_record_against_schema(prov, "provenance.schema.json"):
            errors.append(f"[{p_id}] Schema error: {err}")

        src_hash = prov.get("source_hash", "")
        if not SHA256_RE.match(src_hash):
            errors.append(f"[{p_id}] Invalid SHA-256 source_hash: {src_hash}")

        if prov.get("verification_status") == "FAILED":
            errors.append(f"[{p_id}] Provenance verification_status is FAILED")

    if referencing_objects:
        for obj in referencing_objects:
            obj_id = obj.get("dataset_id") or obj.get("judgment_id") or obj.get("annotation_id") or "<UNKNOWN>"
            ref = obj.get("provenance_reference")
            if not ref:
                errors.append(f"[{obj_id}] Missing provenance_reference")
            elif ref not in prov_ids:
                errors.append(f"[{obj_id}] Unresolved provenance_reference: {ref}")

    return errors


def main() -> int:
    prov = load_json(EXAMPLES_DIR / "synthetic_provenance.json")
    ds = load_yaml(EXAMPLES_DIR / "synthetic_dataset_record.yaml")
    jdg = load_json(EXAMPLES_DIR / "synthetic_judgment_metadata.json")
    ann = load_json(EXAMPLES_DIR / "synthetic_annotation.json")

    errors = validate_provenance_records([prov], [ds, jdg, ann])
    passed = len(errors) == 0
    append_audit_record(
        "validate_provenance",
        "PASS" if passed else "FAIL",
        {"error_count": len(errors), "errors": errors},
    )
    if passed:
        print("PASS: All provenance records and references validated.")
        return 0
    print("FAIL: Provenance validation errors:", file=sys.stderr)
    for err in errors:
        print(f"  - {err}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
