"""Multi-format taxonomy exporter (JSON, CSV, YAML, SKOS-inspired JSON-LD & Turtle)."""

from __future__ import annotations

import csv
import json
import sqlite3
from pathlib import Path
from typing import List

import yaml

from .taxonomy_manager import TaxonomyManager, utc_now


class TaxonomyExporter:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
        self.manager = TaxonomyManager(conn)

    def _record_export(self, fmt: str, out_path: Path, count: int) -> None:
        self.conn.execute(
            """
            INSERT INTO taxonomy_export_batches (export_format, output_path, records_exported, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (fmt, str(out_path), count, utc_now()),
        )
        self.conn.commit()

    def export_json(self, out_path: Path) -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        concepts = [c.model_dump() for c in self.manager.list_concepts()]
        payload = {"taxonomy_version": "1.0.0", "exported_at": utc_now(), "concepts": concepts}
        out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        self._record_export("json", out_path, len(concepts))
        return out_path

    def export_yaml(self, out_path: Path) -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        concepts = [c.model_dump() for c in self.manager.list_concepts()]
        payload = {"taxonomy_version": "1.0.0", "exported_at": utc_now(), "concepts": concepts}
        out_path.write_text(yaml.safe_dump(payload, sort_keys=False, allow_unicode=True), encoding="utf-8")
        self._record_export("yaml", out_path, len(concepts))
        return out_path

    def export_csv(self, out_path: Path) -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        concepts = self.manager.list_concepts()
        fieldnames = [
            "concept_id", "scheme_id", "preferred_label", "english_label",
            "alternative_labels", "definition", "domain", "concept_type",
            "broader_concept_ids", "narrower_concept_ids", "related_concept_ids",
            "source_references", "language", "status", "review_status",
            "is_synthetic", "taxonomy_version",
        ]
        with out_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for c in concepts:
                writer.writerow({
                    "concept_id": c.concept_id,
                    "scheme_id": c.scheme_id,
                    "preferred_label": c.preferred_label,
                    "english_label": c.english_label or "",
                    "alternative_labels": "; ".join(c.alternative_labels),
                    "definition": c.definition,
                    "domain": c.domain,
                    "concept_type": c.concept_type,
                    "broader_concept_ids": "; ".join(c.broader_concept_ids),
                    "narrower_concept_ids": "; ".join(c.narrower_concept_ids),
                    "related_concept_ids": "; ".join(c.related_concept_ids),
                    "source_references": "; ".join(c.source_references),
                    "language": c.language,
                    "status": c.status,
                    "review_status": c.review_status,
                    "is_synthetic": str(c.is_synthetic),
                    "taxonomy_version": c.taxonomy_version,
                })
        self._record_export("csv", out_path, len(concepts))
        return out_path

    def export_jsonld(self, out_path: Path) -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        concepts = self.manager.list_concepts()
        graph: List[dict] = []
        for c in concepts:
            node = {
                "@id": f"jpais:{c.concept_id}",
                "@type": "skos:Concept",
                "skos:inScheme": {"@id": f"jpais:{c.scheme_id}"},
                "skos:prefLabel": {"@value": c.preferred_label, "@language": c.language},
                "skos:definition": {"@value": c.definition, "@language": c.language},
                "skos:scopeNote": {"@value": c.scope_note, "@language": c.language},
                "jpais:status": c.status,
                "jpais:reviewStatus": c.review_status,
            }
            if c.alternative_labels:
                node["skos:altLabel"] = [{"@value": a, "@language": c.language} for a in c.alternative_labels]
            if c.broader_concept_ids:
                node["skos:broader"] = [{"@id": f"jpais:{b}"} for b in c.broader_concept_ids]
            if c.narrower_concept_ids:
                node["skos:narrower"] = [{"@id": f"jpais:{n}"} for n in c.narrower_concept_ids]
            if c.related_concept_ids:
                node["skos:related"] = [{"@id": f"jpais:{r}"} for r in c.related_concept_ids]
            graph.append(node)

        doc = {
            "@context": {
                "skos": "http://www.w3.org/2004/02/skos/core#",
                "jpais": "https://jpais-ijc.local/taxonomy/",
            },
            "note": "SKOS-inspired JSON-LD export (not formally W3C SHACL-validated).",
            "@graph": graph,
        }
        out_path.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
        self._record_export("jsonld", out_path, len(concepts))
        return out_path

    def export_turtle(self, out_path: Path) -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        concepts = self.manager.list_concepts()
        lines = [
            "# SKOS-inspired RDF/Turtle export for JPAIS-IJC 04-legal-taxonomy",
            "# Note: Not formally validated against W3C RDF/SKOS validators.",
            "@prefix skos: <http://www.w3.org/2004/02/skos/core#> .",
            "@prefix jpais: <https://jpais-ijc.local/taxonomy/> .",
            "",
        ]
        for c in concepts:
            esc_pref = c.preferred_label.replace('"', '\\"')
            esc_def = c.definition.replace('"', '\\"')
            lines.append(f"jpais:{c.concept_id} a skos:Concept ;")
            lines.append(f'    skos:inScheme jpais:{c.scheme_id} ;')
            lines.append(f'    skos:prefLabel "{esc_pref}"@{c.language} ;')
            for b in c.broader_concept_ids:
                lines.append(f"    skos:broader jpais:{b} ;")
            for n in c.narrower_concept_ids:
                lines.append(f"    skos:narrower jpais:{n} ;")
            for r in c.related_concept_ids:
                lines.append(f"    skos:related jpais:{r} ;")
            lines.append(f'    skos:definition "{esc_def}"@{c.language} .')
            lines.append("")

        out_path.write_text("\n".join(lines), encoding="utf-8")
        self._record_export("ttl", out_path, len(concepts))
        return out_path
