"""Pytest fixtures for JPAIS-IJC 04-legal-taxonomy."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.db import init_db
from src.taxonomy_manager import TaxonomyManager


@pytest.fixture
def seeded_conn(tmp_path: Path):
    db_path = tmp_path / "test_taxonomy.sqlite"
    conn = init_db(db_path, recreate=True)
    mgr = TaxonomyManager(conn)
    mgr.load_repository_seed(BASE_DIR)
    yield conn
    conn.close()


@pytest.fixture
def empty_conn(tmp_path: Path):
    db_path = tmp_path / "empty_taxonomy.sqlite"
    conn = init_db(db_path, recreate=True)
    yield conn
    conn.close()
