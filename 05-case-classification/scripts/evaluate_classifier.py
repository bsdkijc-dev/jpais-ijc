#!/usr/bin/env python3
"""Evaluate classifier outputs against synthetic human-verified pilot reference labels."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from interfaces.upstream_compatibility import adapt_judgment_payload
from src.classification_engine import ClassificationEngine
from src.evaluation_engine import EvaluationEngine


def run_pilot_evaluation() -> dict:
    corpus = json.loads((ROOT / "datasets" / "synthetic" / "pilot_judgments.json").read_text(encoding="utf-8"))
    gt = json.loads((ROOT / "datasets" / "evaluation" / "pilot_ground_truth.json").read_text(encoding="utf-8"))
    gt_by_id = {r["judgment_id"]: r for r in gt["records"]}

    engine = ClassificationEngine(db=None)
    y_dom_true, y_dom_pred = [], []
    y_stg_true, y_stg_pred = [], []
    y_iss_true, y_iss_pred = [], []

    for raw in corpus:
        res = engine.classify_judgment(adapt_judgment_payload(raw), dry_run=True)
        jid = raw["judgment_id"]
        ref = gt_by_id[jid]
        by_dim = {}
        for c in res["classifications"]:
            by_dim.setdefault(c.classification_dimension, []).append(c.taxonomy_concept_id)

        y_dom_true.append(ref["legal_domain"])
        y_dom_pred.append(by_dim.get("legal_domain", ["UNMAPPED"])[0])

        y_stg_true.append(ref["procedural_stage"])
        y_stg_pred.append(by_dim.get("procedural_stage", ["UNMAPPED"])[0])

        y_iss_true.append(set(ref["legal_issues"]))
        y_iss_pred.append(set(by_dim.get("legal_issue", [])))

    return {
        "is_synthetic": True,
        "legal_domain": EvaluationEngine.evaluate_single_label(y_dom_true, y_dom_pred),
        "procedural_stage": EvaluationEngine.evaluate_single_label(y_stg_true, y_stg_pred),
        "legal_issue_multilabel": EvaluationEngine.evaluate_multilabel(y_iss_true, y_iss_pred),
    }


def main() -> None:
    summary = run_pilot_evaluation()
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
