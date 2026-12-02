"""Inter-annotator agreement (Cohen's kappa, Fleiss' kappa) with assumption checks and span F1."""

from __future__ import annotations

from collections import Counter
from typing import Any, Sequence

import numpy as np


def cohens_kappa(rater1: Sequence[str], rater2: Sequence[str]) -> dict[str, Any]:
    if len(rater1) != len(rater2):
        raise ValueError("Rater sequences must have equal length.")
    n = len(rater1)
    if n == 0:
        return {"kappa": 0.0, "observed_agreement": 0.0, "warning": "EMPTY_SAMPLE"}

    labels = sorted(set(rater1) | set(rater2))
    c1 = Counter(rater1)
    c2 = Counter(rater2)
    po = sum(1 for a, b in zip(rater1, rater2) if a == b) / n
    pe = sum((c1[lbl] / n) * (c2[lbl] / n) for lbl in labels)

    if abs(1.0 - pe) < 1e-12:
        return {
            "kappa": 1.0 if po == 1.0 else 0.0,
            "observed_agreement": round(po, 4),
            "warning": "DEGENERATE_CLASS_DISTRIBUTION_PE_EQ_1",
        }
    kappa = (po - pe) / (1.0 - pe)
    max_prop = max(max(c1.values()), max(c2.values())) / n
    warning = "HIGH_CLASS_SKEW" if max_prop > 0.85 else None
    return {
        "kappa": round(float(kappa), 4),
        "observed_agreement": round(float(po), 4),
        "warning": warning,
    }


def fleiss_kappa(ratings_matrix: Sequence[Sequence[int]]) -> dict[str, Any]:
    """ratings_matrix: shape (N_items, N_categories) with counts of raters per category."""
    mat = np.asarray(ratings_matrix, dtype=float)
    if mat.ndim != 2 or mat.shape[0] == 0 or mat.shape[1] < 2:
        return {"kappa": 0.0, "warning": "INVALID_OR_EMPTY_MATRIX"}
    n_items, _ = mat.shape
    row_sums = mat.sum(axis=1)
    if not np.allclose(row_sums, row_sums[0]) or row_sums[0] < 2:
        return {"kappa": 0.0, "warning": "UNEQUAL_OR_INSUFFICIENT_RATERS_PER_ITEM"}
    n_raters = float(row_sums[0])
    p_j = mat.sum(axis=0) / (n_items * n_raters)
    p_e = float(np.sum(p_j**2))
    p_i = (np.sum(mat**2, axis=1) - n_raters) / (n_raters * (n_raters - 1.0))
    p_bar = float(np.mean(p_i))
    if abs(1.0 - p_e) < 1e-12:
        return {"kappa": 1.0 if p_bar == 1.0 else 0.0, "warning": "DEGENERATE_PE_EQ_1"}
    kappa = (p_bar - p_e) / (1.0 - p_e)
    return {"kappa": round(float(kappa), 4), "observed_agreement": round(p_bar, 4), "warning": None}


def span_iou(span_a: tuple[int, int], span_b: tuple[int, int]) -> float:
    inter = max(0, min(span_a[1], span_b[1]) - max(span_a[0], span_b[0]))
    union = max(span_a[1], span_b[1]) - min(span_a[0], span_b[0])
    return (inter / union) if union > 0 else 0.0
