#!/usr/bin/env python3
"""Master JPAIS-IJC governance, CSV register, and publication gate validator."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from typing import Any

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from validation.validate_dataset_registry import validate_dataset_records, validate_judgment_records
from validation.validate_provenance import validate_provenance_records
from validation.validate_schemas import (
    BASE_DIR,
    EXAMPLES_DIR,
    append_audit_record,
    load_json,
    load_yaml,
    run_schema_validation,
    validate_record_against_schema,
)

DISALLOWED_REVIEWERS = {"AUTOMATED", "AI", "BOT", "SYSTEM", "AUTO_APPROVE", ""}
PUBLISHABLE_CLASSIFICATIONS = {"P0", "S0"}

REQUIRED_CSV_HEADERS: dict[str, list[str]] = {
    "GOVERNANCE_REGISTER.csv": [
        "governance_id", "governance_area", "document_name", "owner_role",
        "responsible_role", "review_status", "approval_status", "effective_date",
        "review_date", "version",
    ],
    "STANDARDS_REGISTER.csv": [
        "standard_id", "standard_name", "scope", "mandatory_or_advisory",
        "applicable_directories", "version", "status", "approval_reference",
    ],
    "DATA_CLASSIFICATION_REGISTER.csv": [
        "classification_code", "classification_name", "meaning", "default_treatment",
        "republication_allowed", "human_review_required", "encryption_required",
        "audit_logging_required", "notes",
    ],
    "APPROVAL_REGISTER.csv": [
        "approval_id", "object_type", "object_id", "action", "submitted_by",
        "reviewed_by", "decision", "conditions", "evidence_reference", "timestamp",
    ],
    "VERSION_REGISTER.csv": [
        "object_id", "object_type", "current_version", "previous_version",
        "change_summary", "changed_by", "review_status", "release_status",
    ],
}


def validate_csv_registers(base_dir: Path = BASE_DIR) -> list[str]:
    errors: list[str] = []
    for filename, expected_headers in REQUIRED_CSV_HEADERS.items():
        path = base_dir / filename
        if not path.exists():
            errors.append(f"Missing required register: {filename}")
            continue
        with path.open("r", encoding="utf-8") as f:
            reader = csv.reader(f)
            headers = next(reader, None)
            if headers != expected_headers:
                errors.append(f"{filename} header mismatch: expected {expected_headers}, got {headers}")
    return errors


def validate_approval_record(approval: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    app_id = approval.get("approval_id", "<UNKNOWN>")
    for err in validate_record_against_schema(approval, "approval.schema.json"):
        errors.append(f"[{app_id}] Schema error: {err}")

    reviewer = str(approval.get("reviewer_role", "")).strip().upper()
    if reviewer in DISALLOWED_REVIEWERS:
        errors.append(f"[{app_id}] Automated or missing reviewer_role prohibited: '{approval.get('reviewer_role')}'")
    return errors


def validate_publication_gate(
    dataset: dict[str, Any],
    provenance_map: dict[str, dict[str, Any]],
    approval_map: dict[str, dict[str, Any]],
) -> list[str]:
    """Enforce mandatory controls before allowing RELEASED publication_status."""
    errors: list[str] = []
    ds_id = dataset.get("dataset_id", "<UNKNOWN>")
    pub_status = dataset.get("publication_status")

    if pub_status != "RELEASED":
        return errors

    classification = dataset.get("classification")
    if classification not in PUBLISHABLE_CLASSIFICATIONS:
        errors.append(
            f"[{ds_id}] Publication blocked: classification '{classification}' cannot be RELEASED (must be P0 or S0)."
        )

    if dataset.get("legal_review_status") != "APPROVED":
        errors.append(f"[{ds_id}] Publication blocked: legal_review_status must be APPROVED.")

    privacy_status = dataset.get("privacy_review_status")
    if classification == "S0":
        if privacy_status not in {"APPROVED", "NOT_APPLICABLE_SYNTHETIC"}:
            errors.append(f"[{ds_id}] Publication blocked: invalid privacy_review_status '{privacy_status}' for S0.")
    elif privacy_status != "APPROVED":
        errors.append(f"[{ds_id}] Publication blocked: privacy_review_status must be APPROVED.")

    if dataset.get("quality_status") != "PASSED":
        errors.append(f"[{ds_id}] Publication blocked: quality_status must be PASSED.")

    prov_ref = dataset.get("provenance_reference")
    if not prov_ref or prov_ref not in provenance_map:
        errors.append(f"[{ds_id}] Publication blocked: missing or unresolved provenance_reference '{prov_ref}'.")

    app_ref = dataset.get("approval_reference")
    if not app_ref or app_ref not in approval_map:
        errors.append(f"[{ds_id}] Publication blocked: missing or unresolved approval_reference '{app_ref}'.")
    else:
        app_rec = approval_map[app_ref]
        errors.extend(validate_approval_record(app_rec))
        if app_rec.get("decision") not in {"APPROVED", "APPROVED_WITH_CONDITIONS"}:
            errors.append(
                f"[{ds_id}] Publication blocked: approval '{app_ref}' decision is '{app_rec.get('decision')}', not APPROVED."
            )

    return errors


def run_governance_validation() -> tuple[bool, list[str]]:
    all_errors: list[str] = []

    schema_ok, schema_errs = run_schema_validation()
    if not schema_ok:
        all_errors.extend(schema_errs)

    all_errors.extend(validate_csv_registers(BASE_DIR))

    ds = load_yaml(EXAMPLES_DIR / "synthetic_dataset_record.yaml")
    jdg = load_json(EXAMPLES_DIR / "synthetic_judgment_metadata.json")
    ann = load_json(EXAMPLES_DIR / "synthetic_annotation.json")
    prov = load_json(EXAMPLES_DIR / "synthetic_provenance.json")
    app = load_json(EXAMPLES_DIR / "synthetic_approval.json")

    all_errors.extend(validate_dataset_records([ds], BASE_DIR / "VERSION_REGISTER.csv"))
    all_errors.extend(validate_judgment_records([jdg]))
    all_errors.extend(validate_provenance_records([prov], [ds, jdg, ann]))
    all_errors.extend(validate_approval_record(app))
    all_errors.extend(
        validate_publication_gate(
            ds,
            {prov["provenance_id"]: prov},
            {app["approval_id"]: app},
        )
    )

    passed = len(all_errors) == 0
    append_audit_record(
        "validate_governance",
        "PASS" if passed else "FAIL",
        {"error_count": len(all_errors), "errors": all_errors},
    )
    return passed, all_errors


def main() -> int:
    passed, errors = run_governance_validation()
    if passed:
        print("PASS: All governance registers, schemas, provenance, and publication controls passed.")
        return 0
    print("FAIL: Governance validation failed:", file=sys.stderr)
    for err in errors:
        print(f"  - {err}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
