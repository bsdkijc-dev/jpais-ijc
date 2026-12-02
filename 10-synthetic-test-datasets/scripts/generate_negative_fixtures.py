#!/usr/bin/env python3
"""Generate and isolate all 35 S0_NEGATIVE_FIXTURE adversarial scenarios."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core import ConfigurationManager, SeedManager, ProvenanceManager, ChunkedExporter
from src.generators import EconomicJusticeFactory
from src.generators.negative_fixture_factory import NegativeFixtureFactory


def main() -> None:
    cfg = ConfigurationManager(ROOT)
    seed = int(cfg.raw["default_seed"])
    factory = EconomicJusticeFactory(SeedManager(seed), cfg.raw["economic_justice_tracks"])
    clean = factory.generate_all_domains(10)
    manifest = json.loads((ROOT / "datasets" / "micro" / "manifest.json").read_text(encoding="utf-8"))

    neg_factory = NegativeFixtureFactory()
    fixtures = neg_factory.generate_35_fixtures(clean, manifest)

    out_path = ROOT / "datasets" / "negative_test_fixtures" / "negative_fixtures.jsonl"
    exporter = ChunkedExporter(chunk_size=cfg.chunk_size, min_disk_multiplier=cfg.min_disk_multiplier)
    info = exporter.write_jsonl_stream(out_path, fixtures)

    prov = ProvenanceManager(cfg.sqlite_path, cfg.schema_sql_path)
    run_id = manifest["run_id"]
    with prov.connect() as conn:
        for f in fixtures:
            conn.execute(
                """
                INSERT OR REPLACE INTO synthetic_edge_cases
                (fixture_id, run_id, scenario_code, classification, expected_validator_result, payload_json)
                VALUES (?, ?, ?, 'S0_NEGATIVE_FIXTURE', ?, ?)
                """,
                (f["fixture_id"], run_id, f["scenario_code"], f["expected_validator_result"], json.dumps(f["payload"])),
            )
    print(json.dumps({"fixtures_written": len(fixtures), "sha256": info["sha256"]}, indent=2))


if __name__ == "__main__":
    main()
