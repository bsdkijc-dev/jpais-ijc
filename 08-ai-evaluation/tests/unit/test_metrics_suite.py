"""Unit tests for all metric modules."""

from __future__ import annotations

import pytest

from src.metrics.agreement_metrics import cohens_kappa, fleiss_kappa, span_iou
from src.metrics.classification_metrics import (
    compute_classification_metrics,
    compute_multilabel_metrics,
    expected_calibration_error,
    hierarchical_consistency_rate,
)
from src.metrics.extraction_metrics import compute_field_extraction_metrics
from src.metrics.graph_metrics import compute_graph_metrics
from src.metrics.grounding_metrics import compute_grounding_metrics
from src.metrics.retrieval_metrics import (
    average_precision,
    compute_retrieval_suite,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)


def test_classification_metrics_perfect():
    res = compute_classification_metrics(["A", "B", "A"], ["A", "B", "A"], [0.9, 0.9, 0.9])
    assert res["accuracy"] == 1.0
    assert res["macro_f1"] == 1.0
    assert res["micro_f1"] == 1.0
    assert res["weighted_f1"] == 1.0


def test_classification_imbalance_ratio():
    res = compute_classification_metrics(["A", "A", "A", "A", "B"], ["A", "A", "A", "A", "A"])
    assert res["imbalance_ratio"] == 4.0
    assert res["macro_f1"] < res["accuracy"]


def test_expected_calibration_error_bounds():
    ece = expected_calibration_error(["A", "B"], ["A", "A"], [1.0, 1.0])
    assert 0.0 <= ece <= 1.0
    assert ece == pytest.approx(0.5, abs=1e-4)


def test_multilabel_metrics():
    res = compute_multilabel_metrics([{"A", "B"}, {"C"}], [{"A", "B"}, {"C", "D"}])
    assert res["exact_subset_accuracy"] == 0.5
    assert res["multilabel_recall"] == 1.0
    assert res["multilabel_precision"] == 0.75


def test_hierarchical_consistency_rate():
    rate = hierarchical_consistency_rate([("WANPRESTASI", "PERDATA"), ("KORUPSI", "PERDATA")], {"WANPRESTASI": "PERDATA", "KORUPSI": "PIDANA"})
    assert rate == 0.5


def test_cohens_kappa_agreement():
    res = cohens_kappa(["A", "B", "A", "B"], ["A", "B", "A", "A"])
    assert 0.0 < res["kappa"] < 1.0
    assert res["observed_agreement"] == 0.75


def test_cohens_kappa_degenerate_distribution_warns():
    res = cohens_kappa(["A", "A", "A"], ["A", "A", "A"])
    assert res["warning"] == "DEGENERATE_CLASS_DISTRIBUTION_PE_EQ_1"


def test_fleiss_kappa_valid():
    mat = [[3, 0, 0], [0, 3, 0], [1, 2, 0]]
    res = fleiss_kappa(mat)
    assert res["warning"] is None
    assert res["kappa"] > 0.3


def test_fleiss_kappa_unequal_raters_warns():
    res = fleiss_kappa([[3, 0], [2, 0]])
    assert res["warning"] == "UNEQUAL_OR_INSUFFICIENT_RATERS_PER_ITEM"


def test_span_iou():
    assert span_iou((0, 10), (5, 15)) == pytest.approx(5 / 15)
    assert span_iou((0, 5), (10, 15)) == 0.0


def test_retrieval_precision_recall_mrr_map_ndcg():
    ret = ["D2", "D1", "D3"]
    rel = {"D1", "D3"}
    assert precision_at_k(ret, rel, 2) == 0.5
    assert recall_at_k(ret, rel, 2) == 0.5
    assert reciprocal_rank(ret, rel) == 0.5
    assert average_precision(ret, rel) == pytest.approx((0.5 + 2 / 3) / 2)
    assert 0.0 < ndcg_at_k(ret, {"D1": 2.0, "D3": 1.0}, 3) <= 1.0


def test_retrieval_suite_duplicate_rate():
    suite = compute_retrieval_suite([{"retrieved_ids": ["D1", "D1"], "relevant_ids": ["D1"]}], k=2)
    assert suite["duplicate_retrieval_rate"] == 0.5


def test_extraction_metrics():
    gold = [{"court": "PN JKT", "date": "2025-01-01"}]
    pred = [{"court": "PN JKT", "date": None}]
    res = compute_field_extraction_metrics(gold, pred, ["court", "date"])
    assert res["exact_match_accuracy"] == 0.0
    assert res["missing_field_rate"] == 0.5
    assert res["field_precision"] == 1.0


def test_graph_metrics_temporal_violation():
    nodes = [
        {"node_id": "N1", "node_type": "Judgment", "provenance_source": "S1"},
        {"node_id": "N2", "node_type": "Judgment", "provenance_source": "S2"},
    ]
    edges = [
        {"source_id": "N1", "target_id": "N2", "relation_type": "CITES", "source_date": "2023-01-01", "target_date": "2025-01-01", "provenance_source": "S1"}
    ]
    res = compute_graph_metrics(nodes, edges)
    assert res["invalid_edge_rate"] == 1.0


def test_grounding_metrics_abstention():
    claims = [
        {"cited_source_id": "S1", "citation_valid": True, "supported_by_source": True, "no_source_exists": False, "abstained": False},
        {"cited_source_id": None, "citation_valid": False, "supported_by_source": False, "no_source_exists": True, "abstained": True},
    ]
    res = compute_grounding_metrics(claims)
    assert res["citation_precision"] == 1.0
    assert res["appropriate_abstention_rate"] == 1.0
