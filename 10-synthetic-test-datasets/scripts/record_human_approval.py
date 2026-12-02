#!/usr/bin/env python3
"""Record explicit human review and approval decision in SQLite and manifest.json."""

import argparse
import json
from pathlib import Path
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core import ConfigurationManager, ProvenanceManager


def record_approval(
    run_id: str,
    approver: str,
    decision: str,
    target: str,
    rationale: str,
    profile: str = "micro",
) -> dict:
    if decision not in ("APPROVED", "REJECTED"):
        raise ValueError("decision must be 'APPROVED' or 'REJECTED'")
    if target not in ("LOCAL_ONLY", "GITHUB_BSDKIJC_DEV", "KAGGLE_JUDICIALCOLLEGE"):
        raise ValueError("Invalid target destination")

    cfg = ConfigurationManager(ROOT)
    prov = ProvenanceManager(cfg.sqlite_path, cfg.schema_sql_path)
    now = prov.utc_now()

    with prov.connect() as conn:
        run_row = conn.execute("SELECT lifecycle_state FROM generation_runs WHERE run_id = ?", (run_id,)).fetchone()
        if not run_row:
            raise ValueError(f"Run ID '{run_id}' not found in generation_runs.")

        conn.execute(
            """
            INSERT OR REPLACE INTO dataset_release_reviews
            (review_id, run_id, reviewer, checklist_passed, notes, reviewed_at_utc)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (f"REV-{run_id}", run_id, approver, 1 if decision == "APPROVED" else 0, rationale, now),
        )
        conn.execute(
            """
            INSERT OR REPLACE INTO human_approvals
            (approval_id, run_id, approver, decision, target_destination, decided_at_utc, rationale)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (f"APR-{run_id}", run_id, approver, decision, target, now, rationale),
        )
        conn.execute(
            "INSERT INTO audit_logs (log_id, run_id, actor, action, details_json, logged_at_utc) VALUES (?, ?, ?, 'HUMAN_APPROVAL', ?, ?)",
            (f"LOG-{run_id}-APR-{uuid.uuid4().hex[:8]}", run_id, approver, json.dumps({"decision": decision, "target": target}), now),
        )

    if decision == "APPROVED":
        prov.transition_state(run_id, "HUMAN_REVIEWED", actor=approver)
        prov.transition_state(run_id, "APPROVED_FOR_RELEASE", actor=approver)

    manifest_path = ROOT / "datasets" / profile / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if decision == "APPROVED":
            manifest["lifecycle_state"] = "APPROVED_FOR_RELEASE"
        manifest["human_approval"] = {
            "approver": approver,
            "decision": decision,
            "target_destination": target,
            "decided_at_utc": now,
            "rationale": rationale,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    return {"run_id": run_id, "approver": approver, "decision": decision, "target": target, "decided_at_utc": now}


def main() -> None:
    parser = argparse.ArgumentParser(description="Record human approval for S0_SYNTHETIC release gate")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--approver", required=True)
    parser.add_argument("--decision", required=True, choices=["APPROVED", "REJECTED"])
    parser.add_argument("--target", default="GITHUB_BSDKIJC_DEV", choices=["LOCAL_ONLY", "GITHUB_BSDKIJC_DEV", "KAGGLE_JUDICIALCOLLEGE"])
    parser.add_argument("--rationale", default="Manual S0_SYNTHETIC privacy and schema sign-off")
    parser.add_argument("--profile", default="micro")
    args = parser.parse_args()

    res = record_approval(args.run_id, args.approver, args.decision, args.target, args.rationale, args.profile)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
