#!/usr/bin/env python3
"""Generate markdown reports and downstream JSON exports."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from interfaces.downstream_exporter import DownstreamExporter
from scripts.evaluate_classifier import run_pilot_evaluation
from src.database import ClassificationDatabase
from src.reporting import ReportingService
from src.taxonomy_resolver import TaxonomyResolver


def main() -> None:
    db = ClassificationDatabase(ROOT / "database" / "classification.sqlite")
    taxonomy = TaxonomyResolver(auto_discover=True)
    eval_summary = run_pilot_evaluation()
    reporter = ReportingService(db, taxonomy, ROOT / "reports")
    generated = reporter.generate_all(eval_summary=eval_summary)
    export_path = DownstreamExporter(db).write_json_export(
        ROOT / "reports" / "downstream_export_preview.json"
    )
    print(
        f"Generated {len(generated)} reports and downstream export at {export_path} "
        f"(agent_005_connected={taxonomy.agent_005_connected})."
    )


if __name__ == "__main__":
    main()
