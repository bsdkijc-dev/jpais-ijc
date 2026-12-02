#!/usr/bin/env python3
"""Automated scale & SQLite auto-fill pipeline (small=100, medium=1000, large=10000, stress=25000)."""

import argparse
import json
from pathlib import Path
import resource
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core import ConfigurationManager, SeedManager, ProvenanceManager, ChunkedExporter
from src.generators import EconomicJusticeFactory
from src.validators import S0Validator


def populate_sqlite_domains(prov: ProvenanceManager, run_id: str, seed: int, datasets: dict) -> None:
    now = prov.utc_now()
    with prov.connect() as conn:
        for r in datasets["judgments"]:
            conn.execute(
                """
                INSERT OR REPLACE INTO synthetic_documents
                (judgment_id, run_id, case_id, court_id, classification, economic_justice_track, complexity_level, decision_date, watermark_present, payload_json)
                VALUES (?, ?, ?, ?, 'S0_SYNTHETIC', ?, ?, ?, 1, ?)
                """,
                (r["judgment_id"], run_id, r["case_id"], r["court_id"], r["economic_justice_track"], r["complexity_level"], r["decision_date"], json.dumps(r)),
            )
            conn.execute(
                """
                INSERT OR REPLACE INTO synthetic_provenance
                (provenance_id, run_id, entity_type, entity_id, seed_used, created_at_utc, sha256_digest)
                VALUES (?, ?, 'judgment', ?, ?, ?, ?)
                """,
                (f"PRV-{r['judgment_id']}", run_id, r["judgment_id"], seed, now, prov.sha256_obj(r)),
            )
        for r in datasets["metadata"]:
            conn.execute(
                "INSERT OR REPLACE INTO synthetic_metadata (meta_id, judgment_id, run_id, classification, noise_profile, payload_json) VALUES (?, ?, ?, 'S0_SYNTHETIC', ?, ?)",
                (r["meta_id"], r["judgment_id"], run_id, r["noise_profile"], json.dumps(r)),
            )
        for r in datasets["annotations"]:
            conn.execute(
                "INSERT OR REPLACE INTO synthetic_annotations (annotation_id, judgment_id, run_id, classification, epistemic_label, payload_json) VALUES (?, ?, ?, 'S0_SYNTHETIC', ?, ?)",
                (r["annotation_id"], r["judgment_id"], run_id, r["epistemic_label"], json.dumps(r)),
            )
        for r in datasets["taxonomy"]:
            conn.execute(
                "INSERT OR REPLACE INTO synthetic_taxonomy (concept_id, run_id, classification, concept_tag, preferred_label, broader_concept, payload_json) VALUES (?, ?, 'S0_SYNTHETIC', 'TEST_ONLY_CONCEPT', ?, ?, ?)",
                (r["concept_id"], run_id, r["preferred_label"], r["broader_concept"], json.dumps(r)),
            )
        for r in datasets["classifications"]:
            conn.execute(
                "INSERT OR REPLACE INTO synthetic_classifications (cls_id, judgment_id, run_id, classification, split_name, primary_label, payload_json) VALUES (?, ?, ?, 'S0_SYNTHETIC', ?, ?, ?)",
                (r["cls_id"], r["judgment_id"], run_id, r["split_name"], r["primary_label"], json.dumps(r)),
            )
        for g in datasets["knowledge_graph"]:
            for n in g["nodes"]:
                conn.execute(
                    "INSERT OR REPLACE INTO synthetic_graph_nodes (node_id, run_id, classification, node_type, payload_json) VALUES (?, ?, 'S0_SYNTHETIC', ?, ?)",
                    (n["node_id"], run_id, n["node_type"], json.dumps(n)),
                )
            for e in g["edges"]:
                conn.execute(
                    "INSERT OR REPLACE INTO synthetic_graph_relationships (edge_id, run_id, source_node_id, target_node_id, relationship_type, classification, payload_json) VALUES (?, ?, ?, ?, ?, 'S0_SYNTHETIC', ?)",
                    (e["edge_id"], run_id, e["source_node_id"], e["target_node_id"], e["relationship_type"], json.dumps(e)),
                )
        for r in datasets["memory"]:
            conn.execute(
                "INSERT OR REPLACE INTO synthetic_memory_records (memory_id, judgment_id, run_id, classification, query_type, payload_json) VALUES (?, ?, ?, 'S0_SYNTHETIC', ?, ?)",
                (r["memory_id"], r["judgment_id"], run_id, r["query_type"], json.dumps(r)),
            )
        for q in datasets["retrieval_benchmark"]:
            conn.execute(
                "INSERT OR REPLACE INTO synthetic_queries (query_id, run_id, classification, query_text, payload_json) VALUES (?, ?, 'S0_SYNTHETIC', ?, ?)",
                (q["query_id"], run_id, q["query_text"], json.dumps(q)),
            )
            for idx, pj in enumerate(q["passage_judgments"]):
                conn.execute(
                    "INSERT OR REPLACE INTO synthetic_relevance_labels (rel_id, query_id, judgment_id, run_id, relevance_grade, classification) VALUES (?, ?, ?, ?, ?, 'S0_SYNTHETIC')",
                    (f"REL-{q['query_id']}-{idx:02d}", q["query_id"], pj["judgment_id"], run_id, pj["relevance_grade"]),
                )
        for r in datasets["grounding"]:
            conn.execute(
                "INSERT OR REPLACE INTO synthetic_answer_claims (claim_id, judgment_id, run_id, classification, grounding_label, payload_json) VALUES (?, ?, ?, 'S0_SYNTHETIC', ?, ?)",
                (r["claim_id"], r["judgment_id"], run_id, r["grounding_label"], json.dumps(r)),
            )


def run_scale_profile(profile: str, seed_override: int | None = None) -> dict:
    cfg = ConfigurationManager(ROOT)
    seed = seed_override if seed_override is not None else int(cfg.raw["default_seed"])
    count = cfg.get_profile_count(profile)
    run_id = f"RUN-{profile.upper()}-{seed}"

    prov = ProvenanceManager(cfg.sqlite_path, cfg.schema_sql_path)
    prov.start_run(run_id, cfg.raw["generator_version"], cfg.raw["schema_version"], profile, seed, cfg.raw)

    datasets = EconomicJusticeFactory(SeedManager(seed), cfg.raw["economic_justice_tracks"]).generate_all_domains(count)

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

    val_id = f"VAL-{run_id}-{uuid.uuid4().hex[:6]}"
    with prov.connect() as conn:
        conn.execute(
            "INSERT INTO dataset_validation_runs (validation_id, run_id, validation_mode, passed, error_count, executed_at_utc) VALUES (?, ?, 'STRICT', ?, ?, ?)",
            (val_id, run_id, 1 if report.passed else 0, len(report.errors), prov.utc_now()),
        )
    if not report.passed:
        raise RuntimeError(f"STRICT validation failed for {profile}: {report.errors[:3]}")

    populate_sqlite_domains(prov, run_id, seed, datasets)
    manifest["validation_status"] = "PASSED_STRICT"
    prov.complete_run(run_id, sum(record_counts.values()), manifest, file_hashes)

    for state in ("SCHEMA_VALIDATED", "QUALITY_VALIDATED", "PROVENANCE_VALIDATED", "PRIVACY_REVIEWED"):
        prov.transition_state(run_id, state)
        manifest["lifecycle_state"] = state

    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    peak_rss_mb = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2)
    return {
        "run_id": run_id,
        "profile": profile,
        "total_records": sum(record_counts.values()),
        "lifecycle_state": manifest["lifecycle_state"],
        "peak_rss_mb": peak_rss_mb,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Auto-fill next scale profile(s) with full SQLite population")
    parser.add_argument("--profiles", nargs="+", default=["small", "medium"], choices=["micro", "small", "medium", "large", "stress"])
    args = parser.parse_args()
    results = [run_scale_profile(p) for p in args.profiles]
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
