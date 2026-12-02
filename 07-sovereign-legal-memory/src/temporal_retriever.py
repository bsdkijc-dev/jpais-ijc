"""
Temporal Legal Memory & Historical Law Retriever.
Evaluates whether provisions were in force on a given judgment or query date,
resolves amendment/repeal chains, and marks unverified effective dates as UNCERTAIN.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from src.memory_manager import MemoryManager


class TemporalRetriever:
    def __init__(self, manager: MemoryManager) -> None:
        self.manager = manager

    def check_provision_at_date(self, provision_id: str, target_date: str) -> Dict[str, Any]:
        row = self.manager.conn.execute(
            "SELECT * FROM temporal_provisions WHERE provision_id = ?", (provision_id,)
        ).fetchone()
        if not row:
            return {"provision_id": provision_id, "target_date": target_date, "status": "NOT_FOUND", "is_applicable": False}

        prov = dict(row)
        v_from = prov.get("valid_from")
        v_until = prov.get("valid_until")

        if not v_from or prov["temporal_status"] == "UNCERTAIN":
            return {
                **prov,
                "target_date": target_date,
                "applicability_status": "UNCERTAIN",
                "is_applicable": None,
                "reason": "Effective date could not be verified from approved sources.",
            }

        if target_date < v_from:
            status = "NOT_YET_IN_FORCE_ON_DATE"
            applicable = False
        elif v_until and target_date > v_until:
            status = "SUPERSEDED_BEFORE_DATE"
            applicable = False
        else:
            status = "APPLICABLE_ON_DATE"
            applicable = True

        return {
            **prov,
            "target_date": target_date,
            "applicability_status": status,
            "is_applicable": applicable,
        }

    def get_provisions_effective_on(self, target_date: str) -> List[Dict[str, Any]]:
        rows = self.manager.conn.execute("SELECT provision_id FROM temporal_provisions").fetchall()
        results = []
        for r in rows:
            res = self.check_provision_at_date(r["provision_id"], target_date)
            if res.get("applicability_status") == "APPLICABLE_ON_DATE":
                results.append(res)
        return results

    def trace_provision_history(self, provision_id: str) -> List[Dict[str, Any]]:
        chain: List[Dict[str, Any]] = []
        visited = set()
        curr_id: Optional[str] = provision_id
        # Walk backwards to root predecessor first
        while curr_id and curr_id not in visited:
            visited.add(curr_id)
            row = self.manager.conn.execute(
                "SELECT * FROM temporal_provisions WHERE provision_id = ?", (curr_id,)
            ).fetchone()
            if not row:
                break
            curr_id = row["predecessor_id"]
            if not curr_id:
                curr_id = row["provision_id"]
                break

        # Walk forward from root
        visited.clear()
        while curr_id and curr_id not in visited:
            visited.add(curr_id)
            row = self.manager.conn.execute(
                "SELECT * FROM temporal_provisions WHERE provision_id = ?", (curr_id,)
            ).fetchone()
            if not row:
                break
            chain.append(dict(row))
            curr_id = row["successor_id"]
        return chain
