"""Metadata and structured extraction metrics."""

from __future__ import annotations

from typing import Any


def compute_field_extraction_metrics(
    gold_records: list[dict[str, Any]],
    pred_records: list[dict[str, Any]],
    fields: list[str],
) -> dict[str, Any]:
    if len(gold_records) != len(pred_records):
        raise ValueError("gold_records and pred_records must have equal length.")
    if not gold_records or not fields:
        return {
            "exact_match_accuracy": 0.0,
            "field_precision": 0.0,
            "field_recall": 0.0,
            "field_f1": 0.0,
            "missing_field_rate": 0.0,
        }

    exact_matches = 0
    tp = fp = fn = 0
    total_expected = 0
    missing_count = 0

    for g, p in zip(gold_records, pred_records):
        row_exact = True
        for f in fields:
            gv = g.get(f)
            pv = p.get(f)
            if gv is not None and gv != "":
                total_expected += 1
                if pv is None or pv == "":
                    missing_count += 1
                    fn += 1
                    row_exact = False
                elif str(pv).strip() == str(gv).strip():
                    tp += 1
                else:
                    fp += 1
                    fn += 1
                    row_exact = False
            else:
                if pv is not None and pv != "":
                    fp += 1
                    row_exact = False
        if row_exact:
            exact_matches += 1

    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0

    return {
        "exact_match_accuracy": round(exact_matches / len(gold_records), 4),
        "field_precision": round(prec, 4),
        "field_recall": round(rec, 4),
        "field_f1": round(f1, 4),
        "missing_field_rate": round(missing_count / total_expected, 4) if total_expected > 0 else 0.0,
    }
