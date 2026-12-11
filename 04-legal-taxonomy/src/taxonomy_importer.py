"""Validated taxonomy importer for JSON and YAML concept files."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict

import yaml

from .models import ConceptModel
from .taxonomy_manager import TaxonomyManager, utc_now


class TaxonomyImporter:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
        self.manager = TaxonomyManager(conn)

    def import_file(self, file_path: Path, dry_run: bool = True) -> Dict[str, Any]:
        text = file_path.read_text(encoding="utf-8")
        if file_path.suffix.lower() == ".json":
            data = json.loads(text)
        else:
            data = yaml.safe_load(text)

        raw_concepts = data.get("concepts", [])
        imported = 0
        skipped = 0
        errors = []

        for item in raw_concepts:
            try:
                c = ConceptModel(**item)
                if self.manager.get_concept(c.concept_id) is not None:
                    skipped += 1
                    continue
                if not dry_run:
                    self.manager.create_concept(c, actor="taxonomy_importer")
                imported += 1
            except Exception as exc:
                errors.append(str(exc))

        if not dry_run:
            self.conn.execute(
                """
                INSERT INTO taxonomy_import_batches (source_path, dry_run, records_processed, status, created_at)
                VALUES (?, 0, ?, ?, ?)
                """,
                (str(file_path), len(raw_concepts), "COMPLETED_WITH_ERRORS" if errors else "COMPLETED", utc_now()),
            )
            self.conn.commit()

        return {
            "dry_run": dry_run,
            "total": len(raw_concepts),
            "imported": imported,
            "skipped_existing": skipped,
            "errors": errors,
        }
