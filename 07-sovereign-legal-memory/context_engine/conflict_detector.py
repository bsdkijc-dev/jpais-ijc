"""
Conflict & Gap Detector: identifies disputed annotations, differing judicial reasoning,
AI-suggested unverified claims, and missing evidence.
"""
from __future__ import annotations

from typing import Any, Dict, List


def detect_conflicts_and_gaps(records: List[Dict[str, Any]], query_plan: Dict[str, Any]) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []

    if not records:
        findings.append({
            "type": "MISSING_EVIDENCE",
            "severity": "HIGH",
            "description": "No matching records found in the approved corpus or memory store for this query.",
        })
        return findings

    for rec in records:
        status = rec.get("verification_status")
        if status == "DISPUTED":
            findings.append({
                "type": "CONFLICTING_ANNOTATION",
                "severity": "HIGH",
                "memory_id": rec["memory_id"],
                "description": f"Disputed record detected: {rec['summary']}",
            })
        elif status == "AI_SUGGESTED":
            findings.append({
                "type": "UNVERIFIED_AI_SUGGESTION",
                "severity": "MEDIUM",
                "memory_id": rec["memory_id"],
                "description": f"AI-suggested record requires human review before legal reliance: {rec['memory_id']}",
            })
        elif status == "PENDING_HUMAN_REVIEW":
            findings.append({
                "type": "PENDING_REVIEW",
                "severity": "LOW",
                "memory_id": rec["memory_id"],
                "description": f"Record awaiting human verification: {rec['memory_id']}",
            })

    # Detect cross-judgment differences on same taxonomy concept
    judgments = [r for r in records if r["memory_type"] == "JUDGMENT"]
    if len(judgments) >= 2:
        domains = {j.get("legal_domain") for j in judgments}
        dates = sorted({j.get("decision_date") for j in judgments if j.get("decision_date")})
        if len(dates) >= 2 and dates[0][:4] < "2020" and dates[-1][:4] >= "2020":
            findings.append({
                "type": "REGIME_TRANSITION_SPAN",
                "severity": "MEDIUM",
                "description": f"Retrieved judgments span multiple statutory regimes ({dates[0]} to {dates[-1]}). Do not apply post-2020 rules to pre-2020 decisions.",
            })

    for amb in query_plan.get("ambiguities", []):
        findings.append({
            "type": "QUERY_AMBIGUITY",
            "severity": "INFO",
            "description": amb,
        })

    return findings
