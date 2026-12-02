"""Coverage, bias, and error monitoring without inferring judicial bias from frequencies."""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict

from src.database import ClassificationDatabase


class BiasMonitor:
    """Monitors dataset coverage, low-confidence rates, generic categories, and disagreements."""

    def __init__(self, db: ClassificationDatabase) -> None:
        self.db = db

    def generate_diagnostics(self) -> Dict[str, Any]:
        records = self.db.fetch_classifications()
        total = len(records)
        if total == 0:
            return {"total_records": 0, "note": "No classification records in database."}

        domain_counts = Counter(
            r["predicted_label"] for r in records if r["classification_dimension"] == "legal_domain"
        )
        case_type_counts = Counter(
            r["predicted_label"] for r in records if r["classification_dimension"] == "case_type"
        )
        issue_counts = Counter(
            r["predicted_label"] for r in records if r["classification_dimension"] == "legal_issue"
        )
        status_counts = Counter(r["review_status"] for r in records)
        low_conf = [
            r for r in records
            if r["confidence_score"] is not None and float(r["confidence_score"]) < 0.65
        ]
        generic_records = [
            r for r in records
            if "OTHER" in r["taxonomy_concept_id"] or "UNMAPPED" in r["taxonomy_concept_id"]
        ]
        corrected = [r for r in records if r["review_status"] == "VERIFIED_WITH_CORRECTIONS"]
        needs_source = [r for r in records if r["review_status"] == "NEEDS_SOURCE_REVIEW"]

        with self.db.connect() as conn:
            disagreements = conn.execute("SELECT COUNT(*) AS cnt FROM classification_disagreements").fetchone()["cnt"]

        return {
            "total_records": total,
            "domain_distribution": dict(domain_counts),
            "underrepresented_case_types": [k for k, v in case_type_counts.items() if v <= 1],
            "rare_legal_issues": [k for k, v in issue_counts.items() if v <= 1],
            "status_distribution": dict(status_counts),
            "missing_source_passages_count": len(needs_source),
            "low_confidence_count": len(low_conf),
            "generic_or_unmapped_count": len(generic_records),
            "classifier_disagreements_count": int(disagreements),
            "human_correction_count": len(corrected),
            "human_correction_rate": round(len(corrected) / total, 4),
            "interpretation_note": (
                "Frequency distributions reflect corpus/pilot coverage and classifier behavior, "
                "not judicial bias or judicial decision quality."
            ),
        }
