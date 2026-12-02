"""Tests for evaluation metrics, train/test split, leakage prevention, and synthetic separation."""

from __future__ import annotations

import json
from pathlib import Path
import pytest

from src.evaluation_engine import EvaluationEngine
from src.ml_classifier import LocalNaiveBayesClassifier

ROOT = Path(__file__).resolve().parent.parent


def test_29_training_test_separation():
    records = [
        {"judgment_id": f"J-{i}", "primary_domain": "CRIMINAL", "full_text": f"text {i}"}
        for i in range(6)
    ] + [
        {"judgment_id": f"C-{i}", "primary_domain": "CIVIL", "full_text": f"civil {i}"}
        for i in range(6)
    ]
    split = EvaluationEngine.stratified_split(records)
    train_ids = {r["judgment_id"] for r in split["train"]}
    val_ids = {r["judgment_id"] for r in split["validation"]}
    test_ids = {r["judgment_id"] for r in split["test"]}
    assert train_ids.isdisjoint(val_ids)
    assert train_ids.isdisjoint(test_ids)
    assert val_ids.isdisjoint(test_ids)


def test_30_duplicate_leakage_prevention():
    records = [
        {"judgment_id": "J-1", "primary_domain": "CRIMINAL", "full_text": "identical text"},
        {"judgment_id": "J-2", "primary_domain": "CRIMINAL", "full_text": "identical text"},
        {"judgment_id": "J-1", "primary_domain": "CRIMINAL", "full_text": "different text"},
    ]
    unique, removed = EvaluationEngine.deduplicate_records(records)
    assert len(unique) == 1
    assert removed == 2


def test_31_32_33_34_precision_recall_f1_macro_micro():
    y_true = ["A", "A", "B", "B", "C"]
    y_pred = ["A", "B", "B", "B", "C"]
    m = EvaluationEngine.evaluate_single_label(y_true, y_pred)
    assert m["accuracy"] == 0.8
    assert m["per_class"]["A"]["recall"] == 0.5
    assert m["per_class"]["B"]["precision"] == 0.6667
    assert "macro_f1" in m and "micro_f1" in m and "weighted_f1" in m


def test_35_multilabel_evaluation():
    y_true = [{"I1", "I2"}, {"I2"}]
    y_pred = [{"I1", "I2"}, {"I1", "I2"}]
    m = EvaluationEngine.evaluate_multilabel(y_true, y_pred)
    assert m["exact_match_accuracy"] == 0.5
    assert m["hamming_loss"] == 0.25


def test_36_imbalanced_small_data_reporting():
    m = EvaluationEngine.evaluate_single_label(["A", "A", "B"], ["A", "A", "B"])
    assert any("Small dataset" in lim for lim in m["limitations"])
    assert any("Class imbalance" in lim for lim in m["limitations"])


def test_37_synthetic_data_banner_separation():
    pilot = json.loads((ROOT / "datasets" / "synthetic" / "pilot_judgments.json").read_text(encoding="utf-8"))
    for rec in pilot:
        assert rec["is_synthetic"] is True
        assert rec["synthetic_banner"] == "SYNTHETIC — NOT AN OFFICIAL JUDGMENT"


def test_ml_refuses_unverified_labels():
    nb = LocalNaiveBayesClassifier()
    with pytest.raises(ValueError, match="human-verified"):
        nb.fit([{"text": "pidana korupsi", "label": "CRIMINAL", "is_human_verified": False}])


def test_ml_trains_on_verified_labels():
    nb = LocalNaiveBayesClassifier()
    nb.fit(
        [
            {"text": "pidana korupsi kerugian negara", "label": "CRIMINAL", "is_human_verified": True},
            {"text": "gugatan wanprestasi perdata", "label": "CIVIL", "is_human_verified": True},
        ]
    )
    preds = nb.predict_proba("korupsi kerugian negara")
    assert preds[0][0] == "CRIMINAL"
