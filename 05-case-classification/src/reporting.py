"""Markdown report generator for 05-case-classification."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from src.bias_monitor import BiasMonitor
from src.database import ClassificationDatabase
from src.taxonomy_resolver import TaxonomyResolver


class ReportingService:
    """Generates inventory, quality, taxonomy coverage, error analysis, and queue reports."""

    def __init__(self, db: ClassificationDatabase, taxonomy: TaxonomyResolver, reports_dir: str | Path) -> None:
        self.db = db
        self.taxonomy = taxonomy
        self.reports_dir = Path(reports_dir)
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def generate_all(self, eval_summary: Dict[str, Any] | None = None) -> Dict[str, str]:
        records = self.db.fetch_classifications()
        diag = BiasMonitor(self.db).generate_diagnostics()
        generated: Dict[str, str] = {}

        # 1. classification-inventory.md
        inv_lines = [
            "# Classification Inventory Report",
            "",
            f"- Total Classification Records: **{len(records)}**",
            f"- Synthetic Records Flagged: **{sum(1 for r in records if r['is_synthetic'])}**",
            f"- Status Distribution: `{diag.get('status_distribution', {})}`",
            "",
            "## Records by Dimension",
        ]
        dim_counts: Dict[str, int] = {}
        for r in records:
            dim_counts[r["classification_dimension"]] = dim_counts.get(r["classification_dimension"], 0) + 1
        for dim, cnt in sorted(dim_counts.items()):
            inv_lines.append(f"- `{dim}`: {cnt}")
        inv_path = self.reports_dir / "classification-inventory.md"
        inv_path.write_text("\n".join(inv_lines) + "\n", encoding="utf-8")
        generated["classification-inventory.md"] = str(inv_path)

        # 2. taxonomy-coverage.md
        used_concepts = {r["taxonomy_concept_id"] for r in records}
        total_concepts = len(self.taxonomy.concepts_by_id)
        cov_lines = [
            "# Taxonomy Coverage Report",
            "",
            f"- Taxonomy Source: `{'COMPATIBILITY_STUB_PENDING_AGENT_005' if self.taxonomy.using_compatibility_stub else 'AGENT_005'}`",
            f"- Total Available Concepts: **{total_concepts}**",
            f"- Concepts Observed in Pilot: **{len(used_concepts)}** ({round(len(used_concepts) / max(total_concepts, 1) * 100, 1)}%)",
        ]
        cov_path = self.reports_dir / "taxonomy-coverage.md"
        cov_path.write_text("\n".join(cov_lines) + "\n", encoding="utf-8")
        generated["taxonomy-coverage.md"] = str(cov_path)

        # 3. human-review-queue.md
        pending = [r for r in records if r["review_status"] in ("PENDING_HUMAN_REVIEW", "NEEDS_SOURCE_REVIEW", "DISPUTED")]
        q_lines = [
            "# Human Review Queue Report",
            "",
            f"- Pending / Actionable Records: **{len(pending)}**",
            "",
            "| Classification ID | Judgment ID | Dimension | Proposed Label | Status |",
            "|---|---|---|---|---|",
        ]
        for r in pending[:50]:
            q_lines.append(
                f"| `{r['classification_id']}` | `{r['judgment_id']}` | `{r['classification_dimension']}` | {r['predicted_label']} | `{r['review_status']}` |"
            )
        q_path = self.reports_dir / "human-review-queue.md"
        q_path.write_text("\n".join(q_lines) + "\n", encoding="utf-8")
        generated["human-review-queue.md"] = str(q_path)

        # 4. error-analysis.md
        err_lines = [
            "# Error and Disagreement Analysis",
            "",
            f"- Missing Source Passages (`NEEDS_SOURCE_REVIEW`): **{diag.get('missing_source_passages_count', 0)}**",
            f"- Low Confidence Predictions (`< 0.65`): **{diag.get('low_confidence_count', 0)}**",
            f"- Classifier Disagreements: **{diag.get('classifier_disagreements_count', 0)}**",
            f"- Human Correction Rate: **{diag.get('human_correction_rate', 0.0)}**",
            f"- Underrepresented Case Types: `{diag.get('underrepresented_case_types', [])}`",
            "",
            f"> {diag.get('interpretation_note', '')}",
        ]
        err_path = self.reports_dir / "error-analysis.md"
        err_path.write_text("\n".join(err_lines) + "\n", encoding="utf-8")
        generated["error-analysis.md"] = str(err_path)

        # 5. classification-quality.md & model-evaluation.md
        if eval_summary is not None:
            qual_lines = [
                "# Classification Quality & Model Evaluation Report",
                "",
                "**Dataset Notice:** Pilot evaluation uses synthetic, human-verified reference labels (`SYNTHETIC — NOT AN OFFICIAL JUDGMENT`).",
                "",
                f"- Legal Domain Accuracy: **{eval_summary.get('legal_domain', {}).get('accuracy', 'N/A')}**",
                f"- Legal Domain Macro F1: **{eval_summary.get('legal_domain', {}).get('macro_f1', 'N/A')}**",
                f"- Legal Issue Multi-Label Micro F1: **{eval_summary.get('legal_issue_multilabel', {}).get('micro_f1', 'N/A')}**",
                f"- Legal Issue Hamming Loss: **{eval_summary.get('legal_issue_multilabel', {}).get('hamming_loss', 'N/A')}**",
                "",
                "## Statistical Limitations",
            ]
            for lim in eval_summary.get("legal_domain", {}).get("limitations", []):
                qual_lines.append(f"- {lim}")
            for fname in ("classification-quality.md", "model-evaluation.md"):
                p = self.reports_dir / fname
                p.write_text("\n".join(qual_lines) + "\n", encoding="utf-8")
                generated[fname] = str(p)

        return generated
