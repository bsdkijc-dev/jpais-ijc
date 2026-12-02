#!/usr/bin/env python3
"""Gated release script for GitHub (bsdkijc-dev) and Kaggle (judicialcollege)."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core import ConfigurationManager, ProvenanceManager


def verify_file_hashes(prov: ProvenanceManager, run_id: str) -> tuple[bool, list[str]]:
    errors: list[str] = []
    with prov.connect() as conn:
        rows = conn.execute("SELECT file_path, sha256_hex FROM dataset_hashes WHERE run_id = ?", (run_id,)).fetchall()
    if not rows:
        return False, ["No SHA-256 records found in dataset_hashes."]
    for row in rows:
        fpath = ROOT / row["file_path"]
        if not fpath.exists():
            errors.append(f"Missing file: {row['file_path']}")
            continue
        actual = hashlib.sha256(fpath.read_bytes()).hexdigest()
        if actual != row["sha256_hex"]:
            errors.append(f"SHA-256 mismatch for {row['file_path']}: expected {row['sha256_hex']}, got {actual}")
    return len(errors) == 0, errors


def run_gated_release(run_id: str, profile: str, targets: list[str], execute: bool) -> dict:
    cfg = ConfigurationManager(ROOT)
    prov = ProvenanceManager(cfg.sqlite_path, cfg.schema_sql_path)

    allowed, reason = prov.can_release_externally(run_id)
    if not allowed:
        raise PermissionError(reason)

    hashes_ok, hash_errors = verify_file_hashes(prov, run_id)
    if not hashes_ok:
        raise ValueError("Hash verification failed: " + "; ".join(hash_errors))

    actions = []
    if "kaggle" in targets:
        stage_dir = ROOT / "artifacts_kaggle_stage" / profile
        stage_dir.mkdir(parents=True, exist_ok=True)
        for src in (ROOT / "datasets" / profile).glob("*"):
            if src.is_file():
                shutil.copy2(src, stage_dir / src.name)
        shutil.copy2(ROOT / "kaggle" / "dataset-metadata.json", stage_dir / "dataset-metadata.json")
        cmd = ["kaggle", "datasets", "version", "-p", str(stage_dir), "-m", f"S0_SYNTHETIC {run_id}", "--dir-mode", "zip"]
        if execute:
            subprocess.run(cmd, check=True)
        actions.append({"target": "kaggle", "command": " ".join(cmd), "executed": execute})

    if "github" in targets:
        cmds = [
            ["git", "add", "10-synthetic-test-datasets/"],
            ["git", "commit", "-m", f"Release S0_SYNTHETIC {run_id}"],
            ["git", "push", "origin", "main"],
        ]
        if execute:
            for c in cmds:
                subprocess.run(c, cwd=ROOT.parent, check=True)
        actions.append({"target": "github", "commands": [" ".join(c) for c in cmds], "executed": execute})

    if execute:
        prov.transition_state(run_id, "PUBLISHED", actor="release_push")

    return {"run_id": run_id, "gate_status": "PASSED", "hashes_verified": True, "actions": actions}


def main() -> None:
    parser = argparse.ArgumentParser(description="Gated release pusher (aborts without APPROVED + valid SHA-256)")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--profile", default="micro")
    parser.add_argument("--targets", nargs="+", default=["github", "kaggle"], choices=["github", "kaggle"])
    parser.add_argument("--execute", action="store_true", help="Actually invoke git/kaggle commands (default is dry-run)")
    args = parser.parse_args()

    try:
        res = run_gated_release(args.run_id, args.profile, args.targets, args.execute)
        print(json.dumps(res, indent=2))
    except (PermissionError, ValueError) as exc:
        print(json.dumps({"run_id": args.run_id, "gate_status": "BLOCKED", "reason": str(exc)}, indent=2), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
