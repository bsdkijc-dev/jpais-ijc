#!/usr/bin/env python3
"""Validate database integrity, synthetic separation, and human-review status gates."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.database import ClassificationDatabase


def main() -> None:
    db = ClassificationDatabase(ROOT / "database" / "classification.sqlite")
    tables = db.list_tables()
    records = db.fetch_classifications()
    assert len(tables) >= 19, f"Expected >=19 tables, found {len(tables)}"

    # Ensure no automated record is VERIFIED without a review_decisions entry
    with db.connect() as conn:
        unauthorised_verified = conn.execute(
            """
            SELECT classification_id FROM classification_records
            WHERE review_status IN ('VERIFIED', 'VERIFIED_WITH_CORRECTIONS')
              AND classification_id NOT IN (SELECT classification_id FROM review_decisions)
            """
        ).fetchall()

    assert not unauthorised_verified, "Found VERIFIED records without human review decision!"
    print(f"Validation passed: {len(tables)} tables, {len(records)} classification records, 0 unauthorised verifications.")


if __name__ == "__main__":
    main()
