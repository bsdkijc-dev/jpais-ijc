"""Shared pytest fixtures for JPAIS-IJC 08 AI Evaluation."""

from __future__ import annotations

import pytest

from src.database.migrations import initialise_database


@pytest.fixture()
def temp_db(tmp_path):
    db_file = tmp_path / "test_eval.db"
    initialise_database(db_file)
    return db_file
