"""Shared pytest fixtures for synthetic judgments and annotations."""

from __future__ import annotations

import pytest

from annotation.annotation_engine import AnnotationEngine, build_synthetic_judgment_sample
from database.models import AnnotationDatabase


@pytest.fixture
def memory_db() -> AnnotationDatabase:
    return AnnotationDatabase(":memory:")


@pytest.fixture
def synthetic_judgment() -> tuple[str, dict]:
    return build_synthetic_judgment_sample()


@pytest.fixture
def synthetic_pipeline_result(memory_db: AnnotationDatabase, synthetic_judgment: tuple[str, dict]) -> dict:
    text, metadata = synthetic_judgment
    engine = AnnotationEngine(memory_db)
    return engine.annotate_judgment(judgment_text=text, metadata=metadata)
