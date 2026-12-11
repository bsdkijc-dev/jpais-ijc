"""JSON Schema validation and schema version compatibility checks."""

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List

import jsonschema

DEFAULT_SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schemas" / "judgment_metadata.schema.json"
SUPPORTED_SCHEMA_MAJOR_VERSION = "1"


@dataclass
class ValidationResult:
    is_valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


def load_schema(schema_path: Path = DEFAULT_SCHEMA_PATH) -> Dict[str, Any]:
    with open(schema_path, "r", encoding="utf-8") as f:
        return json.load(f)


def check_schema_version_compatibility(version_str: str) -> ValidationResult:
    parts = version_str.split(".")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        return ValidationResult(False, errors=[f"Invalid semantic schema version: {version_str}"])
    if parts[0] != SUPPORTED_SCHEMA_MAJOR_VERSION:
        return ValidationResult(
            False,
            errors=[f"Incompatible schema major version {parts[0]}; expected {SUPPORTED_SCHEMA_MAJOR_VERSION}"],
        )
    return ValidationResult(True)


def validate_metadata_record(
    record: Dict[str, Any],
    schema_path: Path = DEFAULT_SCHEMA_PATH,
) -> ValidationResult:
    """Validate a canonical metadata record against the JSON schema and version rules."""
    schema = load_schema(schema_path)
    errors: List[str] = []
    warnings: List[str] = []

    validator = jsonschema.Draft202012Validator(schema)
    for err in sorted(validator.iter_errors(record), key=lambda e: list(e.path)):
        path_str = ".".join(str(p) for p in err.path) or "<root>"
        errors.append(f"{path_str}: {err.message}")

    ver = record.get("metadata_schema_version")
    if isinstance(ver, str):
        ver_res = check_schema_version_compatibility(ver)
        errors.extend(ver_res.errors)

    # Enforce rule: unverified metadata cannot be marked VERIFIED or APPROVED_FOR_DOWNSTREAM_USE without reviewer_role & review_timestamp
    qv = record.get("quality_and_verification", {})
    status = qv.get("human_review_status")
    if status in ("VERIFIED", "APPROVED_FOR_DOWNSTREAM_USE"):
        if not qv.get("reviewer_role") or not qv.get("review_timestamp"):
            errors.append(
                f"human_review_status='{status}' requires non-empty reviewer_role and review_timestamp; "
                "automated extraction cannot mark metadata verified"
            )

    return ValidationResult(is_valid=len(errors) == 0, errors=errors, warnings=warnings)
