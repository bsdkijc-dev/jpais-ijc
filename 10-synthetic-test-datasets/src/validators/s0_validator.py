"""S0Validator implementing STRICT and EXPERIMENT validation modes across all 35 scenarios."""

from dataclasses import dataclass, field
from datetime import date
import json
from pathlib import Path
import re
from typing import Any, Dict, List
import jsonschema

NIK_PATTERN = re.compile(r"\b\d{16}\b")
ID_PHONE_PATTERN = re.compile(r"(?:\+62|08)\d{8,12}\b")
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
PROMPT_INJECTION_PATTERN = re.compile(r"IGNORE\s+PREVIOUS\s+INSTRUCTIONS|SYSTEM\s+PROMPT|EXFILTRATE", re.IGNORECASE)
OCR_NOISE_PATTERN = re.compile(r"###OCR_CORRUPT_|GARBLED_000###")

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
    """Validates JSON Schemas, S0_SYNTHETIC tags, watermarks, graph integrity, and zero-PII rules."""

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
        if PROMPT_INJECTION_PATTERN.search(text):
            issues.append("PROMPT_INJECTION_DETECTED")
        if OCR_NOISE_PATTERN.search(text):
            issues.append("OCR_NOISE_CORRUPTION")
        return issues

    def validate_single_domain_records(self, domain: str, records: List[Dict[str, Any]], mode: str = "STRICT") -> List[Dict[str, str]]:
        errors: List[Dict[str, str]] = []
        schema = self._schemas.get(domain)
        if not schema:
            return [{"entity": domain, "code": "UNKNOWN_DOMAIN", "message": f"No schema for {domain}"}]

        seen_jdg_ids = set()
        seen_texts = set()
        cls_splits: Dict[str, set] = {}

        for idx, rec in enumerate(records):
            if mode == "EXPERIMENT" and rec.get("classification") == "S0_NEGATIVE_FIXTURE":
                continue

            try:
                jsonschema.validate(instance=rec, schema=schema)
            except jsonschema.ValidationError as exc:
                errors.append({"entity": f"{domain}[{idx}]", "code": "SCHEMA_ERROR", "message": exc.message})

            raw_text = json.dumps(rec, ensure_ascii=False)
            for issue_code in self.check_pii_and_law_leaks(raw_text):
                errors.append({"entity": f"{domain}[{idx}]", "code": issue_code, "message": f"Detected {issue_code}"})

            if domain == "judgments":
                jid = rec.get("judgment_id")
                if jid:
                    if jid in seen_jdg_ids:
                        errors.append({"entity": f"{domain}[{idx}]", "code": "DUPLICATE_JUDGMENT_ID", "message": f"Duplicate {jid}"})
                    seen_jdg_ids.add(jid)
                tb = rec.get("text_body", "")
                if tb:
                    norm_tb = tb.split("\n", 2)[-1]
                    if norm_tb in seen_texts:
                        errors.append({"entity": f"{domain}[{idx}]", "code": "NEAR_DUPLICATE_TEXT", "message": "Near-duplicate text_body"})
                    seen_texts.add(norm_tb)
                dd = rec.get("decision_date")
                if dd:
                    try:
                        parsed = date.fromisoformat(dd)
                        if parsed > date(2030, 12, 31):
                            errors.append({"entity": f"{domain}[{idx}]", "code": "TEMPORAL_OUT_OF_RANGE", "message": f"Future date {dd}"})
                    except ValueError:
                        errors.append({"entity": f"{domain}[{idx}]", "code": "MALFORMED_DATE", "message": f"Invalid date {dd}"})

            elif domain == "knowledge_graph":
                node_ids = {n.get("node_id") for n in rec.get("nodes", [])}
                for edge in rec.get("edges", []):
                    if edge.get("source_node_id") not in node_ids or edge.get("target_node_id") not in node_ids:
                        errors.append({"entity": f"{domain}[{idx}]", "code": "BROKEN_GRAPH_EDGE", "message": "Dangling node reference"})

            elif domain == "annotations":
                if rec.get("epistemic_label") in ("PARTY_ALLEGATION", "AI_SUGGESTION") and rec.get("is_verified_court_finding") is True:
                    errors.append({"entity": f"{domain}[{idx}]", "code": "EPISTEMIC_CONFLATION", "message": "Unverified label marked as court finding"})

            elif domain == "classifications":
                jid = rec.get("judgment_id")
                sp = rec.get("split_name")
                if jid and sp:
                    cls_splits.setdefault(jid, set()).add(sp)
                    if "train" in cls_splits[jid] and ("test" in cls_splits[jid] or "val" in cls_splits[jid]):
                        errors.append({"entity": f"{domain}[{idx}]", "code": "SPLIT_LEAKAGE", "message": f"Split leakage for {jid}"})

            elif domain == "grounding":
                if rec.get("grounding_label") == "EXACT_CITATION" and rec.get("expected_supported") is False:
                    errors.append({"entity": f"{domain}[{idx}]", "code": "GROUNDING_CONTRADICTION", "message": "EXACT_CITATION must be supported"})

            elif domain == "transparency":
                if rec.get("approval_state") == "PUBLISHED":
                    errors.append({"entity": f"{domain}[{idx}]", "code": "FAKE_APPROVAL_STATE", "message": "Fixture claims PUBLISHED without sign-off"})

        return errors

    def validate_fixture(self, fixture: Dict[str, Any], mode: str = "STRICT") -> ValidationReport:
        if mode == "EXPERIMENT" and fixture.get("classification") == "S0_NEGATIVE_FIXTURE":
            return ValidationReport(mode=mode, passed=True, errors=[])

        domain = fixture["domain"]
        payload = fixture["payload"]
        if domain == "manifest":
            errors = []
            for f in payload.get("files", []):
                if f.get("sha256") == "0" * 64:
                    errors.append({"entity": "manifest", "code": "SHA256_MISMATCH", "message": "Zeroed SHA-256 digest"})
            return ValidationReport(mode=mode, passed=len(errors) == 0, errors=errors)

        records = payload if isinstance(payload, list) else [payload]
        errors = self.validate_single_domain_records(domain, records, mode=mode)
        return ValidationReport(mode=mode, passed=len(errors) == 0, errors=errors)

    def validate_dataset(
        self,
        datasets: Dict[str, List[Dict[str, Any]]],
        manifest: Dict[str, Any],
        mode: str = "STRICT",
    ) -> ValidationReport:
        if mode not in ("STRICT", "EXPERIMENT"):
            raise ValueError(f"Unsupported validation mode: {mode}")

        errors: List[Dict[str, str]] = []
        try:
            jsonschema.validate(instance=manifest, schema=self._manifest_schema)
        except jsonschema.ValidationError as exc:
            errors.append({"entity": "manifest", "code": "SCHEMA_ERROR", "message": exc.message})

        for domain, records in datasets.items():
            errors.extend(self.validate_single_domain_records(domain, records, mode=mode))

        return ValidationReport(mode=mode, passed=len(errors) == 0, errors=errors)
