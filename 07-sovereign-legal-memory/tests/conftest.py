"""Shared pytest fixtures for 07-sovereign-legal-memory."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.memory_manager import MemoryManager
from src.retrieval_orchestrator import RetrievalOrchestrator


@pytest.fixture()
def memory_manager(tmp_path: Path):
    db_path = tmp_path / "test_legal_memory.db"
    mgr = MemoryManager(db_path)
    mgr.initialise_schema()
    mgr.ingest_synthetic_bundle(ROOT / "datasets" / "synthetic" / "synthetic_legal_memory.json")
    yield mgr
    mgr.close()


@pytest.fixture()
def orchestrator(memory_manager: MemoryManager):
    return RetrievalOrchestrator(memory_manager)
