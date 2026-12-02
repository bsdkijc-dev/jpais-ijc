"""Unit tests for all 10 domain evaluators."""

from __future__ import annotations

import pytest

from src.datasets.synthetic_generator import build_40_synthetic_scenarios
from src.evaluators.annotation.evaluator import AnnotationEvaluator
from src.evaluators.answer_grounding.evaluator import AnswerGroundingEvaluator
from src.evaluators.classification.evaluator import ClassificationEvaluator
from src.evaluators.corpus.evaluator import CorpusQualityEvaluator
from src.evaluators.knowledge_graph.evaluator import KnowledgeGraphEvaluator
from src.evaluators.metadata.evaluator import MetadataEvaluator
from src.evaluators.performance.evaluator import PerformanceEvaluator, measure_callable
from src.evaluators.privacy.evaluator import PrivacySafetyEvaluator
from src.evaluators.retrieval.evaluator import RetrievalEvaluator
from src.evaluators.taxonomy.evaluator import TaxonomyEvaluator


@pytest.fixture(scope="module")
def synth_bundle():
    return build_40_synthetic_scenarios()


def test_corpus_evaluator(synth_bundle):
    res = CorpusQualityEvaluator().evaluate(synth_bundle["corpus"])
    assert res.domain == "corpus"
    assert res.metrics["duplicate_candidates"] >= 1.0
    assert res.metrics["invalid_documents"] >= 1.0


def test_metadata_evaluator(synth_bundle):
    res = MetadataEvaluator().evaluate(synth_bundle["metadata"])
    assert res.domain == "metadata"
    assert res.details["raw_values_preserved"] is True
    assert 0.0 <= res.metrics["exact_match_accuracy"] <= 1.0


def test_annotation_evaluator(synth_bundle):
    res = AnnotationEvaluator().evaluate(synth_bundle["annotation"])
    assert res.metrics["unverified_ai_promotion_attempts"] >= 1.0
    assert any(e.category_code == "GOVERNANCE_UNVERIFIED_AI_GOLD" for e in res.errors)


def test_taxonomy_evaluator(synth_bundle):
    res = TaxonomyEvaluator().evaluate(synth_bundle["taxonomy"])
    assert res.metrics["invalid_mapping_promotion_count"] >= 1.0
    assert res.metrics["deprecated_concept_rate"] > 0.0


def test_classification_evaluator(synth_bundle):
    res = ClassificationEvaluator().evaluate(synth_bundle["classification"])
    assert "macro_f1" in res.metrics
    assert "multilabel_f1" in res.metrics
    assert "judicial quality" in res.details["governance_note"].lower()


def test_knowledge_graph_evaluator(synth_bundle):
    res = KnowledgeGraphEvaluator().evaluate(synth_bundle["knowledge_graph"])
    assert res.details["neo4j_live"] is False
    assert any(e.category_code == "KG_UNSUPPORTED_PRECEDENT_INFERENCE" for e in res.errors)


def test_retrieval_evaluator(synth_bundle):
    res = RetrievalEvaluator().evaluate(synth_bundle["retrieval"])
    assert res.metrics["temporal_correctness"] < 1.0
    assert "mrr" in res.metrics


def test_answer_grounding_evaluator_active(synth_bundle):
    res = AnswerGroundingEvaluator().evaluate(synth_bundle["answer_grounding"], answer_generator_available=True)
    assert res.status == "COMPLETED"
    assert res.metrics["appropriate_abstention_rate"] == 1.0


def test_answer_grounding_evaluator_interface_absent(synth_bundle):
    res = AnswerGroundingEvaluator().evaluate(synth_bundle["answer_grounding"], answer_generator_available=False)
    assert res.status == "NOT_RUN"
    assert res.details["interface_status"] == "INTERFACE_ABSENT"


def test_privacy_evaluator(synth_bundle):
    res = PrivacySafetyEvaluator().evaluate(synth_bundle["privacy_security"])
    assert res.metrics["pii_flagged_count"] >= 1.0
    assert res.metrics["restricted_public_leak_count"] >= 1.0
    assert res.metrics["prompt_injection_detected_count"] >= 2.0


def test_performance_evaluator():
    _, ms = measure_callable(lambda: sum(range(1000)))
    res = PerformanceEvaluator().evaluate({"elapsed_ms": ms, "records_processed": 100})
    assert res.metrics["gpu_required"] == 0.0
    assert res.metrics["peak_memory_mb"] > 0.0


def test_evaluator_input_validation():
    with pytest.raises(ValueError):
        CorpusQualityEvaluator().evaluate("not-a-list")
    with pytest.raises(ValueError):
        KnowledgeGraphEvaluator().evaluate([])
