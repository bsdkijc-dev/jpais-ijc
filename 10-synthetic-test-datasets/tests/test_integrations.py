"""Integration adapter tests for Agents 001-010 (10 tests)."""

from pathlib import Path
import sys
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core import ConfigurationManager, SeedManager
from src.generators import EconomicJusticeFactory
from src.integrations.adapters import ADAPTER_REGISTRY

AGENT_DOMAIN_MAP = [
    ("001", "judgments"),
    ("002", "judgments"),
    ("003", "metadata"),
    ("004", "annotations"),
    ("005", "taxonomy"),
    ("006", "classifications"),
    ("007", "knowledge_graph"),
    ("008", "memory"),
    ("009", "retrieval_benchmark"),
    ("010", "transparency"),
]

CFG = ConfigurationManager(ROOT)
DATASETS = EconomicJusticeFactory(SeedManager(20261202), CFG.raw["economic_justice_tracks"]).generate_all_domains(10)


@pytest.mark.parametrize("agent_id,domain", AGENT_DOMAIN_MAP)
def test_agent_adapter_transforms_cleanly(agent_id, domain):
    adapter = ADAPTER_REGISTRY[agent_id]
    transformed = adapter.transform(DATASETS[domain])
    assert len(transformed) == 10
    assert isinstance(transformed[0], dict)
