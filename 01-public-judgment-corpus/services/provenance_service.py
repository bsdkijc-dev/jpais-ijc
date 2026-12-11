"""Provenance and chain-of-custody verification service."""

from __future__ import annotations

import json
import sqlite3
from typing import Any

from services.corpus_registry import log_audit, transaction, utc_now_iso


def verify_provenance_complete(conn: sqlite3.Connection, corpus_document_id: str) -> tuple[bool, list[str]]:
    """Verify that a corpus document has complete, traceable provenance."""
    reasons: list[str] = []
    doc = conn.execute(
        "SELECT * FROM corpus_documents WHERE corpus_document_id = ?",
        (corpus_document_id,),
    ).fetchone()
    if doc is None:
        return False, [f"Document {corpus_document_id} not found"]

    prov = conn.execute(
        "SELECT * FROM provenance_records WHERE corpus_document_id = ?",
        (corpus_document_id,),
    ).fetchone()
    if prov is None:
        return False, ["Missing provenance record"]

    if not prov["source_id"]:
        reasons.append("Missing source_id in provenance")
    if not prov["acquired_at"]:
        reasons.append("Missing acquired_at timestamp")
    if not prov["acquired_by"]:
        reasons.append("Missing acquired_by operator")
    if not prov["original_sha256"]:
        reasons.append("Missing original_sha256")
    if not prov["collection_event_id"]:
        reasons.append("Missing collection_event_id")
    if int(prov["provenance_verified"]) != 1:
        reasons.append("Provenance not marked verified (e.g. missing source_url)")

    try:
        chain = json.loads(prov["custody_chain_json"])
        if not isinstance(chain, list) or len(chain) == 0:
            reasons.append("Empty custody chain")
    except Exception:
        reasons.append("Malformed custody_chain_json")

    return len(reasons) == 0, reasons


def append_custody_step(
    conn: sqlite3.Connection,
    corpus_document_id: str,
    action: str,
    actor_id: str,
    sha256: str,
    storage_path: str,
    notes: str = "",
) -> None:
    prov = conn.execute(
        "SELECT * FROM provenance_records WHERE corpus_document_id = ?",
        (corpus_document_id,),
    ).fetchone()
    if prov is None:
        raise KeyError(f"No provenance record found for {corpus_document_id}")

    chain: list[dict[str, Any]] = json.loads(prov["custody_chain_json"])
    chain.append(
        {
            "step": len(chain) + 1,
            "action": action,
            "timestamp": utc_now_iso(),
            "actor": actor_id,
            "sha256": sha256,
            "storage_path": storage_path,
            "notes": notes,
        }
    )

    with transaction(conn):
        conn.execute(
            "UPDATE provenance_records SET custody_chain_json = ? WHERE provenance_id = ?",
            (json.dumps(chain, ensure_ascii=False), prov["provenance_id"]),
        )
        log_audit(
            conn,
            actor_id=actor_id,
            action="APPEND_CUSTODY_STEP",
            entity_type="PROVENANCE",
            entity_id=prov["provenance_id"],
            previous_state={"step_count": len(chain) - 1},
            new_state={"step_count": len(chain), "last_action": action},
            details=f"Appended custody step {action} for {corpus_document_id}",
        )
