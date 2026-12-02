"""Shared pytest fixtures for JPAIS-IJC 06-legal-knowledge-graph."""

import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.graph_manager import SQLiteGraphBackend
from src.ingestion_pipeline import ingest_dataset


@pytest.fixture
def empty_backend():
    backend = SQLiteGraphBackend(":memory:")
    yield backend
    backend.close()


@pytest.fixture
def mvp_backend():
    backend = SQLiteGraphBackend(":memory:")
    dataset_path = ROOT_DIR / "datasets" / "synthetic" / "synthetic_graph_mvp.json"
    ingest_dataset(backend, dataset_path, manifest_id="MANIFEST-SYNTHETIC-MVP-001", dry_run=False)
    yield backend
    backend.close()
