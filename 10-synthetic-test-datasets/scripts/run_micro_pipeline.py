#!/usr/bin/env python3
"""Phase 4 Micro-Profile Runner (10 linked records across all 10 JPAIS-IJC domains)."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core import ConfigurationManager, SeedManager, ProvenanceManager, ChunkedExporter
from src.generators import EconomicJusticeFactory
from src.validators import S0Validator


def run_profile(profile: str = "micro", seed_override: int | None = None) -> dict:
    cfg = ConfigurationManager(ROOT)
    seed = seed_override if seed_override is not None else int(cfg.raw["default_seed"])
    count = cfg.get_profile_count(profile)

    run_id = f"RUN-{profile.upper()}-{seed}"
    prov = ProvenanceManager(cfg.sqlite_path, cfg.schema_sql_path)
    prov.start_run(
        run_id=run_id,
        generator_version=cfg.raw["generator_version"],
        schema_version=cfg.raw["schema_version"],
        profile_name=profile,
        random_seed=seed,
        config=cfg.raw,
    )

    seed_mgr = SeedManager(seed)
    factory = EconomicJusticeFactory(seed_mgr, cfg.raw["economic_justice_tracks"])
    datasets = factory.generate_all_domains(count)

    out_dir = ROOT / "datasets" / profile
    exporter = ChunkedExporter(chunk_size=cfg.chunk_size, min_disk_multiplier=cfg.min_disk_multiplier)
    exporter.check_disk_headroom(out_dir, estimated_bytes=count * 4096)

    file_hashes = []
    record_counts = {}
    for domain, records in datasets.items():
        info = exporter.write_jsonl_stream(out_dir / f"{domain}.jsonl", records)
        info["path"] = str(Path("datasets") / profile / f"{domain}.jsonl")
        file_hashes.append(info)
        record_counts[domain] = len(records)

    manifest = {
        "manifest_id": f"MAN-{run_id}",
        "run_id": run_id,
        "generator_version": cfg.raw["generator_version"],
        "schema_version": cfg.raw["schema_version"],
        "classification": "S0_SYNTHETIC",
        "lifecycle_state": "GENERATED",
        "profile_name": profile,
        "random_seed": seed,
        "created_at_utc": prov.utc_now(),
        "record_counts": record_counts,
        "files": file_hashes,
        "validation_status": "PENDING",
    }

    validator = S0Validator(ROOT / "schemas")
    report = validator.validate_dataset(datasets, manifest, mode="STRICT")
    if not report.passed:
        raise RuntimeError(f"STRICT validation failed: {report.errors[:3]}")

    manifest["validation_status"] = "PASSED_STRICT"
    prov.complete_run(run_id, sum(record_counts.values()), manifest, file_hashes)

    for state in ("SCHEMA_VALIDATED", "QUALITY_VALIDATED", "PROVENANCE_VALIDATED", "PRIVACY_REVIEWED"):
        prov.transition_state(run_id, state)
        manifest["lifecycle_state"] = state

    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    result = run_profile("micro")
    print(json.dumps({"run_id": result["run_id"], "lifecycle_state": result["lifecycle_state"], "record_counts": result["record_counts"]}, indent=2))
