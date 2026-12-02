"""Single-label, multi-label, hierarchical, calibration, and class-imbalance metrics."""

from __future__ import annotations

from collections import Counter
from typing import Any, Sequence

import numpy as np


def compute_classification_metrics(
    y_true: Sequence[str],
    y_pred: Sequence[str],
    y_prob: Sequence[float] | None = None,
) -> dict[str, Any]:
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must have equal length.")
    if not y_true:
        return {
            "accuracy": 0.0,
            "macro_f1": 0.0,
            "micro_f1": 0.0,
            "weighted_f1": 0.0,
            "per_class": {},
            "confusion_matrix": {},
            "imbalance_ratio": 0.0,
        }

    labels = sorted(set(y_true) | set(y_pred))
    n = len(y_true)
    correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    accuracy = correct / n

    cm: dict[str, dict[str, int]] = {t: {p: 0 for p in labels} for t in labels}
    for t, p in zip(y_true, y_pred):
        cm[t][p] += 1

    per_class: dict[str, dict[str, float]] = {}
    f1s: list[float] = []
    supports: list[int] = []
    tp_total = fp_total = fn_total = 0

    for lbl in labels:
        tp = cm[lbl][lbl]
        fp = sum(cm[other][lbl] for other in labels if other != lbl)
        fn = sum(cm[lbl][other] for other in labels if other != lbl)
        support = sum(cm[lbl].values())
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        per_class[lbl] = {"precision": round(prec, 4), "recall": round(rec, 4), "f1": round(f1, 4), "support": support}
        f1s.append(f1)
        supports.append(support)
        tp_total += tp
        fp_total += fp
        fn_total += fn

    macro_f1 = float(np.mean(f1s)) if f1s else 0.0
    micro_prec = tp_total / (tp_total + fp_total) if (tp_total + fp_total) > 0 else 0.0
    micro_rec = tp_total / (tp_total + fn_total) if (tp_total + fn_total) > 0 else 0.0
    micro_f1 = (2 * micro_prec * micro_rec / (micro_prec + micro_rec)) if (micro_prec + micro_rec) > 0 else 0.0
    total_sup = sum(supports)
    weighted_f1 = sum(f * s for f, s in zip(f1s, supports)) / total_sup if total_sup > 0 else 0.0

    counts = [c for c in Counter(y_true).values() if c > 0]
    imbalance_ratio = (max(counts) / min(counts)) if len(counts) >= 2 else 1.0

    result: dict[str, Any] = {
        "accuracy": round(accuracy, 4),
        "macro_f1": round(macro_f1, 4),
        "micro_f1": round(micro_f1, 4),
        "weighted_f1": round(weighted_f1, 4),
        "per_class": per_class,
        "confusion_matrix": cm,
        "imbalance_ratio": round(float(imbalance_ratio), 4),
    }

    if y_prob is not None and len(y_prob) == n:
        result["ece"] = round(expected_calibration_error(y_true, y_pred, y_prob), 4)

    return result


def expected_calibration_error(
    y_true: Sequence[str],
    y_pred: Sequence[str],
    y_prob: Sequence[float],
    n_bins: int = 10,
) -> float:
    if not y_true:
        return 0.0
    probs = np.asarray(y_prob, dtype=float)
    accs = np.asarray([1.0 if t == p else 0.0 for t, p in zip(y_true, y_pred)], dtype=float)
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    n = len(y_true)
    for i in range(n_bins):
        lo, hi = bins[i], bins[i + 1]
        if i == n_bins - 1:
            mask = (probs >= lo) & (probs <= hi)
        else:
            mask = (probs >= lo) & (probs < hi)
        if np.any(mask):
            ece += (np.sum(mask) / n) * abs(float(np.mean(accs[mask])) - float(np.mean(probs[mask])))
    return float(ece)


def compute_multilabel_metrics(
    y_true_sets: Sequence[set[str]],
    y_pred_sets: Sequence[set[str]],
) -> dict[str, float]:
    if len(y_true_sets) != len(y_pred_sets):
        raise ValueError("y_true_sets and y_pred_sets must have equal length.")
    if not y_true_sets:
        return {"multilabel_precision": 0.0, "multilabel_recall": 0.0, "multilabel_f1": 0.0, "exact_subset_accuracy": 0.0}

    precs, recs, exacts = [], [], []
    for t_set, p_set in zip(y_true_sets, y_pred_sets):
        exacts.append(1.0 if t_set == p_set else 0.0)
        if not t_set and not p_set:
            precs.append(1.0)
            recs.append(1.0)
        else:
            inter = len(t_set & p_set)
            precs.append(inter / len(p_set) if p_set else 0.0)
            recs.append(inter / len(t_set) if t_set else 0.0)

    mp = float(np.mean(precs))
    mr = float(np.mean(recs))
    mf1 = (2 * mp * mr / (mp + mr)) if (mp + mr) > 0 else 0.0
    return {
        "multilabel_precision": round(mp, 4),
        "multilabel_recall": round(mr, 4),
        "multilabel_f1": round(mf1, 4),
        "exact_subset_accuracy": round(float(np.mean(exacts)), 4),
    }


def hierarchical_consistency_rate(
    predicted_paths: Sequence[tuple[str, str]],
    valid_parent_map: dict[str, str],
) -> float:
    if not predicted_paths:
        return 1.0
    valid = 0
    for child, parent in predicted_paths:
        if valid_parent_map.get(child) == parent:
            valid += 1
    return round(valid / len(predicted_paths), 4)
