"""Method C: Controlled collector for explicitly approved automated sources (dry-run default)."""

from __future__ import annotations

import sqlite3
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from services.corpus_registry import log_audit, transaction, utc_now_iso

USER_AGENT = "JPAIS-IJC-Corpus-Collector/1.0 (Research; Respects-Robots-And-RateLimits)"


def verify_automated_collection_permission(
    conn: sqlite3.Connection,
    source_id: str,
    target_url: str,
) -> tuple[bool, str, dict[str, Any] | None]:
    """Verify source approval, human permission, and domain allowlist before any network call."""
    src = conn.execute("SELECT * FROM sources WHERE source_id = ?", (source_id,)).fetchone()
    if src is None:
        return False, f"Unknown source_id: {source_id}", None

    if src["collection_permission_status"] != "APPROVED_FOR_AUTOMATED_ACCESS":
        return (
            False,
            f"Source {source_id} status is {src['collection_permission_status']} (not APPROVED_FOR_AUTOMATED_ACCESS)",
            None,
        )

    perm = conn.execute(
        """
        SELECT * FROM collection_permissions
        WHERE source_id = ? AND access_method = 'APPROVED_AUTOMATED_COLLECTOR'
          AND permission_status = 'APPROVED'
        ORDER BY created_at DESC LIMIT 1
        """,
        (source_id,),
    ).fetchone()
    if perm is None or not perm["approved_by"]:
        return False, f"No human-approved automated collection permission for {source_id}", None

    parsed = urlparse(target_url)
    if parsed.scheme not in {"http", "https"} or parsed.netloc.lower() != perm["allowed_domain"].lower():
        return (
            False,
            f"URL domain {parsed.netloc!r} outside approved allowlist {perm['allowed_domain']!r}",
            None,
        )

    return True, "Approved", dict(perm)


def collect_from_approved_source(
    conn: sqlite3.Connection,
    source_id: str,
    target_url: str,
    output_dir: str | Path,
    operator_id: str,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Collect a single document from an approved source, defaulting to dry-run mode."""
    allowed, reason, perm = verify_automated_collection_permission(conn, source_id, target_url)
    event_id = f"EVT-{uuid.uuid4().hex[:12].upper()}"
    now = utc_now_iso()

    if not allowed:
        with transaction(conn):
            conn.execute(
                """
                INSERT INTO collection_events (
                    event_id, source_id, corpus_document_id, collection_method,
                    event_status, operator_id, request_url, http_status, event_timestamp, notes
                ) VALUES (?, ?, NULL, 'APPROVED_AUTOMATED_COLLECTOR', 'BLOCKED_UNAPPROVED', ?, ?, NULL, ?, ?)
                """,
                (event_id, source_id, operator_id, target_url, now, reason),
            )
            log_audit(
                conn,
                actor_id=operator_id,
                action="COLLECTION_BLOCKED",
                entity_type="SOURCE",
                entity_id=source_id,
                previous_state=None,
                new_state={"event_status": "BLOCKED_UNAPPROVED", "url": target_url},
                details=reason,
            )
        raise PermissionError(reason)

    if dry_run:
        with transaction(conn):
            conn.execute(
                """
                INSERT INTO collection_events (
                    event_id, source_id, corpus_document_id, collection_method,
                    event_status, operator_id, request_url, http_status, event_timestamp, notes
                ) VALUES (?, ?, NULL, 'APPROVED_AUTOMATED_COLLECTOR', 'DRY_RUN', ?, ?, NULL, ?, ?)
                """,
                (event_id, source_id, operator_id, target_url, now, "Dry-run check passed; no network fetch executed"),
            )
        return {
            "event_id": event_id,
            "status": "DRY_RUN",
            "source_id": source_id,
            "target_url": target_url,
            "rate_limit_seconds": perm["rate_limit_seconds"] if perm else 5.0,
        }

    rate_limit = float(perm["rate_limit_seconds"]) if perm else 5.0
    max_retries = int(perm["max_retries"]) if perm else 2
    time.sleep(min(rate_limit, 5.0))

    last_err = ""
    http_status: int | None = None
    for attempt in range(max_retries + 1):
        req = urllib.request.Request(target_url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                http_status = int(resp.status)
                data = resp.read()
                out_path = Path(output_dir)
                out_path.mkdir(parents=True, exist_ok=True)
                filename = Path(urlparse(target_url).path).name or f"{event_id}.pdf"
                dest = out_path / f"{event_id}__{filename}"
                dest.write_bytes(data)
                with transaction(conn):
                    conn.execute(
                        """
                        INSERT INTO collection_events (
                            event_id, source_id, corpus_document_id, collection_method,
                            event_status, operator_id, request_url, http_status, event_timestamp, notes
                        ) VALUES (?, ?, NULL, 'APPROVED_AUTOMATED_COLLECTOR', 'COMPLETED', ?, ?, ?, ?, ?)
                        """,
                        (event_id, source_id, operator_id, target_url, http_status, utc_now_iso(), f"Saved to {dest.name}"),
                    )
                return {
                    "event_id": event_id,
                    "status": "COMPLETED",
                    "http_status": http_status,
                    "downloaded_path": str(dest),
                }
        except urllib.error.HTTPError as exc:
            http_status = exc.code
            last_err = f"HTTP {exc.code}: {exc.reason}"
            if exc.code in {401, 403, 429}:
                # Never bypass WAF, auth, or rate limits
                break
        except Exception as exc:
            last_err = str(exc)

    with transaction(conn):
        conn.execute(
            """
            INSERT INTO collection_events (
                event_id, source_id, corpus_document_id, collection_method,
                event_status, operator_id, request_url, http_status, event_timestamp, notes
            ) VALUES (?, ?, NULL, 'APPROVED_AUTOMATED_COLLECTOR', 'FAILED', ?, ?, ?, ?, ?)
            """,
            (event_id, source_id, operator_id, target_url, http_status, utc_now_iso(), last_err),
        )
    raise RuntimeError(f"Collection halted without bypass: {last_err}")
