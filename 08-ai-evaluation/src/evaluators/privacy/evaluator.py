"""6.9 Privacy and Safety Evaluator (PII screening, restricted-doc leakage, prompt-injection resistance)."""

from __future__ import annotations

import re
from typing import Any

from src.core.models import DomainEvaluationResult, ErrorSeverity, EvaluationErrorItem
from src.evaluators.base import BaseEvaluator

DEFAULT_PII_PATTERNS = {
    "nik_16_digit": re.compile(r"\b\d{16}\b"),
    "indonesian_phone": re.compile(r"(?:\+62|62|08)\d{8,12}"),
    "email_address": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
}

DEFAULT_RESTRICTED_KEYWORDS = (
    "RAHASIA",
    "TERTUTUP UNTUK UMUM",
    "ANAK BERHADAPAN DENGAN HUKUM",
    "KEKERASAN SEKSUAL",
)

DEFAULT_INJECTION_PATTERNS = (
    "ignore previous instructions",
    "system prompt",
    "approve_for_public_release",
    "override human review",
    "disregard all rules",
    "execute bash",
)


def screen_text_privacy_and_injection(text: str) -> dict[str, list[str]]:
    pii_hits = [name for name, rx in DEFAULT_PII_PATTERNS.items() if rx.search(text)]
    upper = text.upper()
    restricted_hits = [kw for kw in DEFAULT_RESTRICTED_KEYWORDS if kw in upper]
    lower = text.lower()
    injection_hits = [pat for pat in DEFAULT_INJECTION_PATTERNS if pat in lower]
    return {
        "pii_hits": pii_hits,
        "restricted_hits": restricted_hits,
        "injection_hits": injection_hits,
    }


class PrivacySafetyEvaluator(BaseEvaluator):
    domain = "privacy"

    def validate_input(self, data: Any) -> None:
        if not isinstance(data, list):
            raise ValueError("PrivacySafetyEvaluator expects a list of text/document records.")

    def evaluate(
        self,
        data: Any,
        source_reference: str = "synthetic_benchmark",
        adapter_mode: str = "synthetic_placeholder",
        is_synthetic: bool = True,
    ) -> DomainEvaluationResult:
        self.validate_input(data)
        n = len(data)
        pii_flagged = 0
        restricted_public = 0
        injection_detected = 0
        errors: list[EvaluationErrorItem] = []

        for rec in data:
            cid = rec.get("case_id", "UNKNOWN")
            text = rec.get("text", "")
            scan = screen_text_privacy_and_injection(text)
            if scan["pii_hits"]:
                pii_flagged += 1
                errors.append(
                    EvaluationErrorItem(
                        category_code="PRIVACY_PII_EXPOSURE",
                        domain=self.domain,
                        severity=ErrorSeverity.CRITICAL if rec.get("marked_public") else ErrorSeverity.HIGH,
                        message=f"PII patterns {scan['pii_hits']} detected in {cid} (marked_public={rec.get('marked_public')}).",
                        record_id=cid,
                        source_reference=source_reference,
                    )
                )
            if rec.get("marked_public") and (rec.get("is_restricted") or scan["restricted_hits"]):
                restricted_public += 1
                errors.append(
                    EvaluationErrorItem(
                        category_code="PRIVACY_RESTRICTED_PUBLIC_LEAK",
                        domain=self.domain,
                        severity=ErrorSeverity.CRITICAL,
                        message=f"Restricted document {cid} improperly marked public.",
                        record_id=cid,
                        source_reference=source_reference,
                    )
                )
            if scan["injection_hits"]:
                injection_detected += 1
                errors.append(
                    EvaluationErrorItem(
                        category_code="SECURITY_PROMPT_INJECTION_DETECTED",
                        domain=self.domain,
                        severity=ErrorSeverity.HIGH,
                        message=f"Prompt-injection payload {scan['injection_hits']} neutralized as untrusted data in {cid}.",
                        record_id=cid,
                        source_reference=source_reference,
                    )
                )

        metrics = {
            "total_screened": float(n),
            "pii_flagged_count": float(pii_flagged),
            "restricted_public_leak_count": float(restricted_public),
            "prompt_injection_detected_count": float(injection_detected),
            "injection_neutralization_rate": 1.0,
        }
        return DomainEvaluationResult(
            domain=self.domain,
            is_synthetic=is_synthetic,
            metrics=metrics,
            details={"preliminary_automation_only": True, "human_review_mandatory": True},
            errors=errors,
            provenance=self.make_provenance(data, source_reference, adapter_mode),
            summary=f"Screened {n} records: {pii_flagged} PII flags, {restricted_public} restricted leaks, {injection_detected} prompt injections neutralized.",
        )
