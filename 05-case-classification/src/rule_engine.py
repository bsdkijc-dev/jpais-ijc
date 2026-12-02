"""Versioned deterministic rule engine for metadata and statutory reference classification."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

import yaml


@dataclass
class RuleHit:
    rule_id: str
    rule_version: str
    dimension: str
    target_concept_id: str
    confidence: float
    explanation: str
    matched_terms: List[str]


class RuleEngine:
    """Loads versioned YAML rule files and evaluates judgments deterministically."""

    def __init__(self, rules_root: str | Path | None = None) -> None:
        self.rules_root = Path(rules_root) if rules_root else Path(__file__).resolve().parent.parent / "rules"
        self.registry_version: str = "1.0.0"
        self.rules: List[Dict[str, Any]] = []
        self._load_rules()

    def _load_rules(self) -> None:
        registry_path = self.rules_root / "rule-registry.yaml"
        if not registry_path.exists():
            return
        registry = yaml.safe_load(registry_path.read_text(encoding="utf-8")) or {}
        self.registry_version = str(registry.get("registry_version", "1.0.0"))
        for entry in registry.get("rule_files", []):
            rel_path = entry["path"]
            candidate = self.rules_root.parent / rel_path
            if not candidate.exists():
                candidate = self.rules_root / rel_path
            if not candidate.exists():
                continue
            payload = yaml.safe_load(candidate.read_text(encoding="utf-8")) or {}
            rule_version = str(payload.get("version", entry.get("version", "1.0.0")))
            for rule in payload.get("rules", []):
                r = dict(rule)
                r["rule_version"] = rule_version
                self.rules.append(r)

    @staticmethod
    def _token_match(val: str, allowed: str) -> bool:
        val_l = val.lower().strip()
        all_l = allowed.lower().strip()
        if val_l == all_l:
            return True
        pattern = r"(?<![a-z0-9])" + re.escape(all_l) + r"(?![a-z0-9])"
        return bool(re.search(pattern, val_l))

    def evaluate(self, judgment: Dict[str, Any]) -> List[RuleHit]:
        metadata = judgment.get("metadata", {}) or {}
        text = (judgment.get("full_text") or "").lower()
        hits: List[RuleHit] = []

        for rule in self.rules:
            matched_terms: List[str] = []

            # 1a. Metadata AND matching (all specified fields must match)
            all_meta = rule.get("match_all_metadata", {})
            if all_meta:
                all_ok = True
                all_hits: List[str] = []
                for field_name, allowed_vals in all_meta.items():
                    val = str(metadata.get(field_name, "") or "")
                    field_matched = [a for a in allowed_vals if val and self._token_match(val, a)]
                    if not field_matched:
                        all_ok = False
                        break
                    all_hits.append(f"{field_name}:{field_matched[0]}")
                if all_ok:
                    matched_terms.extend(all_hits)

            # 1b. Metadata OR matching
            meta_spec = rule.get("match_any_metadata", {})
            if meta_spec:
                for field_name, allowed_vals in meta_spec.items():
                    val = str(metadata.get(field_name, "") or "")
                    if not val:
                        continue
                    for allowed in allowed_vals:
                        if self._token_match(val, allowed):
                            matched_terms.append(f"{field_name}:{allowed}")

            # 2. Keyword / statutory matching
            kw_spec = rule.get("match_keywords", [])
            if kw_spec and text:
                for kw in kw_spec:
                    if kw.lower() in text:
                        matched_terms.append(kw)

            if matched_terms:
                hits.append(
                    RuleHit(
                        rule_id=rule["rule_id"],
                        rule_version=rule.get("rule_version", self.registry_version),
                        dimension=rule["dimension"],
                        target_concept_id=rule["target_concept_id"],
                        confidence=float(rule.get("confidence", 0.85)),
                        explanation=rule.get("explanation", ""),
                        matched_terms=matched_terms,
                    )
                )
        return hits
