"""Real local SQLite FTS5 retrieval adapter for Agent 008 evaluation (Qdrant marked optional/not connected)."""

from __future__ import annotations

import sqlite3
import time
from typing import Any

from src.integrations.adapter_base import BaseUpstreamAdapter


class LocalFTS5RetrievalAdapter(BaseUpstreamAdapter):
    agent_name = "008-sovereign-legal-memory"
    upstream_dirname = "07-sovereign-legal-memory"

    def __init__(self, docs: list[dict[str, Any]] | None = None) -> None:
        super().__init__()
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self.conn.execute(
            "CREATE VIRTUAL TABLE docs_fts USING fts5(doc_id, title, body, judgment_date UNINDEXED, is_synthetic UNINDEXED)"
        )
        if docs:
            self.index_documents(docs)

    def index_documents(self, docs: list[dict[str, Any]]) -> None:
        for d in docs:
            self.conn.execute(
                "INSERT INTO docs_fts (doc_id, title, body, judgment_date, is_synthetic) VALUES (?, ?, ?, ?, ?)",
                (
                    d["doc_id"],
                    d.get("title", ""),
                    d.get("body", ""),
                    d.get("judgment_date", ""),
                    str(d.get("is_synthetic", True)),
                ),
            )
        self.conn.commit()

    def search(self, query: str, limit: int = 5) -> dict[str, Any]:
        t0 = time.perf_counter()
        tokens = [t.strip() for t in query.split() if t.strip().isalnum()]
        fts_query = " OR ".join(tokens) if tokens else '""'
        rows = self.conn.execute(
            "SELECT doc_id, judgment_date, bm25(docs_fts) AS score FROM docs_fts WHERE docs_fts MATCH ? ORDER BY score LIMIT ?",
            (fts_query, limit),
        ).fetchall()
        latency_ms = (time.perf_counter() - t0) * 1000.0
        return {
            "retrieved_ids": [r["doc_id"] for r in rows],
            "latency_ms": round(latency_ms, 3),
            "backend": "sqlite_fts5_bm25",
            "qdrant_status": "OPTIONAL_NOT_CONNECTED",
        }
