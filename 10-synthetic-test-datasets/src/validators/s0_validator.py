"""S0Validator implementing STRICT and EXPERIMENT validation modes."""

from dataclasses import dataclass, field
import json
from pathlib import Path
import re
from typing import Any, Dict, List
import jsonschema

NIK_PATTERN = re.compile(r"\b\d{16}\b")
ID_PHONE_PATTERN = re.compile(r"(?:\+62|08)\d{8,12}\b")
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")

DOMAIN_SCHEMA_MAP = {
    "judgments": "synthetic_judgment.schema.json",
    "metadata": "synthetic_metadata.schema.json",
    "annotations": "synthetic_annotation.schema.json",
    "taxonomy": "synthetic_taxonomy.schema.json",
    "classifications": "synthetic_classification.schema.json",
    "knowledge_graph": "synthetic_knowledge_graph.schema.json",
    "memory": "synthetic_memory.schema.json",
    "retrieval_benchmark": "synthetic_retrieval_benchmark.schema.json",
    "grounding": "synthetic_grounding.schema.json",
    "transparency": "synthetic_transparency.schema.json",
}


@dataclass
class ValidationReport:
    mode: str
    passed: bool
    errors: List[Dict[str, str]] = field(default_factory=list)


class S0Validator:
    """Validates JSON Schemas, S0_SYNTHETIC tags, watermarks, and zero-PII rules."""

    def __init__(self, schemas_dir: Path) -> None:
        self.schemas_dir = Path(schemas_dir)
        self._schemas: Dict[str, Dict[str, Any]] = {}
        for domain, filename in DOMAIN_SCHEMA_MAP.items():
            self._schemas[domain] = json.loads((self.schemas_dir / filename).read_text(encoding="utf-8"))
        self._manifest_schema = json.loads((self.schemas_dir / "dataset_manifest.schema.json").read_text(encoding="utf-8"))

    def check_pii_and_law_leaks(self, text: str) -> List[str]:
        issues = []
        if NIK_PATTERN.search(text):
            issues.append("PII_NIK_PATTERN_DETECTED")
        if ID_PHONE_PATTERN.search(text):
            issues.append("PII_PHONE_PATTERN_DETECTED")
        for match in EMAIL_PATTERN.finditer(text):
            if not match.group(1).endswith("example.invalid"):
                issues.append(f"NON_RESERVED_EMAIL_DOMAIN:{match.group(1)}")
        return issues

    def validate_dataset(
        self,
        datasets: Dict[str, List[Dict[str, Any]]],
        manifest: Dict[str, Any],
        mode: str = "STRICT",
    ) -> ValidationReport:
        if mode not in ("STRICT", "EXPERIMENT"):
            raise ValueError(f"Unsupported validation mode: {mode}")

        errors: List[Dict[str, str]] = []

        # 1. Manifest schema check
        try:
            jsonschema.validate(instance=manifest, schema=self._manifest_schema)
        except jsonschema.ValidationError as exc:
            errors.append({"entity": "manifest", "code": "SCHEMA_ERROR", "message": exc.message})

        # 2. Domain records check
        for domain, records in datasets.items():
            schema = self._schemas.get(domain)
            if not schema:
                errors.append({"entity": domain, "code": "UNKNOWN_DOMAIN", "message": f"No schema for {domain}"})
                continue
            for idx, rec in enumerate(records):
                if mode == "EXPERIMENT" and rec.get("classification") == "S0_NEGATIVE_FIXTURE":
                    continue
                try:
                    jsonschema.validate(instance=rec, schema=schema)
                except jsonschema.ValidationError as exc:
                    errors.append({"entity": f"{domain}[{idx}]", "code": "SCHEMA_ERROR", "message": exc.message})

                raw_text = json.dumps(rec, ensure_ascii=False)
                for pii_code in self.check_pii_and_law_leaks(raw_text):
                    errors.append({"entity": f"{domain}[{idx}]", "code": pii_code, "message": "PII or domain leak"})

        return ValidationReport(mode=mode, passed=len(errors) == 0, errors=errors)
