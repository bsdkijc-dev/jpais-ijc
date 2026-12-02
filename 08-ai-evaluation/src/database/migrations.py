"""SQLite schema initialization and migration runner."""

from __future__ import annotations

from pathlib import Path

from src.core.config import PACKAGE_ROOT
from src.core.models import utc_now_iso
from src.database.connection import transaction

SCHEMA_PATH = PACKAGE_ROOT / "database" / "schema.sql"
MIGRATIONS_DIR = PACKAGE_ROOT / "database" / "migrations"


def initialise_database(db_path: str | Path | None = None) -> list[str]:
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    applied: list[str] = []
    with transaction(db_path) as conn:
        conn.executescript(schema_sql)
        conn.execute("PRAGMA foreign_keys = ON;")
        existing = {
            row["migration_id"]
            for row in conn.execute("SELECT migration_id FROM schema_migrations").fetchall()
        }
        if MIGRATIONS_DIR.exists():
            for mig_file in sorted(MIGRATIONS_DIR.glob("*.sql")):
                mig_id = mig_file.name
                if mig_id not in existing:
                    conn.executescript(mig_file.read_text(encoding="utf-8"))
                    conn.execute(
                        "INSERT INTO schema_migrations (migration_id, applied_at) VALUES (?, ?)",
                        (mig_id, utc_now_iso()),
                    )
                    applied.append(mig_id)
    return applied
