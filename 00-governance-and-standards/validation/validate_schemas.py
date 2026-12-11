#!/usr/bin/env python3
"""Validate all JPAIS-IJC JSON schemas, YAML templates, and synthetic examples."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator, ValidationError

BASE_DIR = Path(__file__).resolve().parent.parent
SCHEMAS_DIR = BASE_DIR / "schemas"
TEMPLATES_DIR = BASE_DIR / "templates"
EXAMPLES_DIR = BASE_DIR / "examples"
AUDIT_LOG_PATH = BASE_DIR / "reports" / "audit_log.jsonl"


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_yaml(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def append_audit_record(tool: str, status: str, details: dict[str, Any], audit_path: Path = AUDIT_LOG_PATH) -> None:
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tool": tool,
        "status": status,
        "details": details,
    }
    with audit_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def validate_record_against_schema(record: dict[str, Any], schema_name: str) -> list[str]:
    schema_path = SCHEMAS_DIR / schema_name
    schema = load_json(schema_path)
    validator = Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(record), key=lambda e: list(e.path))
    return [f"{list(err.path)}: {err.message}" for err in errors]


def run_schema_validation() -> tuple[bool, list[str]]:
    errors: list[str] = []

    required_schemas = [
        "dataset.schema.json",
        "judgment_metadata.schema.json",
        "annotation.schema.json",
        "provenance.schema.json",
        "approval.schema.json",
    ]
    for s_name in required_schemas:
        s_path = SCHEMAS_DIR / s_name
        if not s_path.exists():
            errors.append(f"Missing schema: {s_name}")
            continue
        try:
            schema = load_json(s_path)
            Draft202012Validator.check_schema(schema)
        except Exception as exc:
            errors.append(f"Invalid JSON schema {s_name}: {exc}")

    yaml_templates = [
        ("dataset_registration_template.yaml", "dataset.schema.json"),
        ("judgment_metadata_template.yaml", "judgment_metadata.schema.json"),
        ("annotation_template.yaml", "annotation.schema.json"),
    ]
    for t_name, s_name in yaml_templates:
        t_path = TEMPLATES_DIR / t_name
        if not t_path.exists():
            errors.append(f"Missing template: {t_name}")
            continue
        try:
            data = load_yaml(t_path)
            if not isinstance(data, dict):
                errors.append(f"Template {t_name} did not parse to a mapping")
            else:
                for msg in validate_record_against_schema(data, s_name):
                    errors.append(f"Template {t_name} -> {msg}")
        except Exception as exc:
            errors.append(f"YAML parse error in {t_name}: {exc}")

    example_mappings = [
        ("synthetic_dataset_record.yaml", "dataset.schema.json", "yaml"),
        ("synthetic_judgment_metadata.json", "judgment_metadata.schema.json", "json"),
        ("synthetic_annotation.json", "annotation.schema.json", "json"),
        ("synthetic_provenance.json", "provenance.schema.json", "json"),
        ("synthetic_approval.json", "approval.schema.json", "json"),
    ]
    for e_name, s_name, fmt in example_mappings:
        e_path = EXAMPLES_DIR / e_name
        if not e_path.exists():
            errors.append(f"Missing example: {e_name}")
            continue
        try:
            data = load_yaml(e_path) if fmt == "yaml" else load_json(e_path)
            for msg in validate_record_against_schema(data, s_name):
                errors.append(f"Example {e_name} -> {msg}")
        except Exception as exc:
            errors.append(f"Example parse error in {e_name}: {exc}")

    passed = len(errors) == 0
    append_audit_record(
        "validate_schemas",
        "PASS" if passed else "FAIL",
        {"error_count": len(errors), "errors": errors},
    )
    return passed, errors


def main() -> int:
    passed, errors = run_schema_validation()
    if passed:
        print("PASS: All JSON schemas, YAML templates, and synthetic examples validated successfully.")
        return 0
    print("FAIL: Schema validation errors detected:", file=sys.stderr)
    for err in errors:
        print(f"  - {err}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
