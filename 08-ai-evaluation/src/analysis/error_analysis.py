"""Error aggregation and severity breakdown across evaluation runs."""

from __future__ import annotations

import sqlite3
from collections import Counter
from typing import Any


def summarize_run_errors(conn: sqlite3.Connection, evaluation_run_id: str) -> dict[str, Any]:
    rows = conn.execute(
        """
        SELECT domain, category_code, severity, record_id, message, source_reference, review_status
        FROM evaluation_errors
        WHERE evaluation_run_id = ?
        ORDER BY severity DESC, domain ASC
        """,
        (evaluation_run_id,),
    ).fetchall()

    by_severity = Counter(r["severity"] for r in rows)
    by_domain = Counter(r["domain"] for r in rows)
    by_category = Counter(r["category_code"] for r in rows)
    items = [dict(r) for r in rows]
    return {
        "total_errors": len(items),
        "by_severity": dict(by_severity),
        "by_domain": dict(by_domain),
        "by_category": dict(by_category),
        "errors": items,
    }
