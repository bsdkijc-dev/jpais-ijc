"""Inter-Annotator Agreement (IAA) calculation with statistical assumption guards."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any


def percentage_agreement(labels_a: list[str], labels_b: list[str]) -> float:
    if len(labels_a) != len(labels_b) or not labels_a:
        raise ValueError("Label lists must be non-empty and of equal length.")
    matches = sum(1 for a, b in zip(labels_a, labels_b) if a == b)
    return round(matches / len(labels_a), 4)


def cohens_kappa(labels_a: list[str], labels_b: list[str]) -> tuple[float | None, str | None]:
    """Compute Cohen's kappa for two independent annotators with degenerate-marginal guard."""
    if len(labels_a) != len(labels_b) or not labels_a:
        raise ValueError("Label lists must be non-empty and of equal length.")
    n = len(labels_a)
    if n < 5:
        return None, "Sample size < 5: Cohen's kappa statistical assumptions not met."

    po = sum(1 for a, b in zip(labels_a, labels_b) if a == b) / n
    counts_a = Counter(labels_a)
    counts_b = Counter(labels_b)
    categories = set(counts_a) | set(counts_b)
    pe = sum((counts_a[c] / n) * (counts_b[c] / n) for c in categories)
    if abs(1.0 - pe) < 1e-12:
        return None, "Expected agreement pe=1.0 (zero marginal variance); kappa undefined."
    return round((po - pe) / (1.0 - pe), 4), None


def fleiss_kappa(ratings_matrix: list[list[str]]) -> tuple[float | None, str | None]:
    """Compute Fleiss' kappa where each item row has >= 2 independent rater labels."""
    if not ratings_matrix or len(ratings_matrix) < 5:
        return None, "Sample size < 5: Fleiss' kappa statistical assumptions not met."
    n_raters = len(ratings_matrix[0])
    if n_raters < 2 or any(len(row) != n_raters for row in ratings_matrix):
        raise ValueError("All items must have the same number of raters (>= 2).")

    categories = sorted({lbl for row in ratings_matrix for lbl in row})
    n_items = len(ratings_matrix)
    total_ratings = n_items * n_raters

    cat_counts = Counter(lbl for row in ratings_matrix for lbl in row)
    pe = sum((cat_counts[c] / total_ratings) ** 2 for c in categories)

    p_i_sum = 0.0
    for row in ratings_matrix:
        rc = Counter(row)
        p_i = (sum(c * c for c in rc.values()) - n_raters) / (n_raters * (n_raters - 1))
        p_i_sum += p_i
    p_bar = p_i_sum / n_items

    if abs(1.0 - pe) < 1e-12:
        return None, "Expected agreement pe=1.0 (zero marginal variance); Fleiss' kappa undefined."
    return round((p_bar - pe) / (1.0 - pe), 4), None


def confusion_matrix_and_disagreements(labels_a: list[str], labels_b: list[str]) -> dict[str, Any]:
    matrix: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    disagreements: dict[str, int] = defaultdict(int)
    for a, b in zip(labels_a, labels_b):
        matrix[a][b] += 1
        if a != b:
            disagreements[f"{a} -> {b}"] += 1
    return {
        "confusion_matrix": {k: dict(v) for k, v in matrix.items()},
        "category_disagreements": dict(disagreements),
    }


def evaluate_agreement(
    *,
    labels_a: list[str],
    labels_b: list[str],
    annotation_mode: str = "INDEPENDENT_ANNOTATION",
) -> dict[str, Any]:
    pct = percentage_agreement(labels_a, labels_b)
    kappa, note = cohens_kappa(labels_a, labels_b)
    cm = confusion_matrix_and_disagreements(labels_a, labels_b)
    if annotation_mode != "INDEPENDENT_ANNOTATION":
        note = (
            "Measurements reflect AI_VERIFICATION_CHECK (reviewing AI-generated labels), "
            "not independent dual annotation."
        )
    return {
        "annotation_mode": annotation_mode,
        "item_count": len(labels_a),
        "percentage_agreement": pct,
        "cohens_kappa": kappa,
        "statistical_note": note,
        **cm,
    }
