"""Multi-format taxonomy exporter (JSON, CSV, YAML, SKOS-inspired JSON-LD & Turtle)."""

from __future__ import annotations

import csv
import json
import sqlite3
from pathlib import Path
from typing import List

import yaml

from . import __version__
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
        payload = {"taxonomy_version": __version__, "exported_at": utc_now(), "concepts": concepts}
        out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        self._record_export("json", out_path, len(concepts))
        return out_path

    def export_yaml(self, out_path: Path) -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        concepts = [c.model_dump() for c in self.manager.list_concepts()]
        payload = {"taxonomy_version": __version__, "exported_at": utc_now(), "concepts": concepts}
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
            "is_synthetic", "taxonomy_version", "legal_provision_references", "valid_from",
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
                    "legal_provision_references": "; ".join(c.legal_provision_references),
                    "valid_from": c.valid_from or "",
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
                "skos:scopeNote": {"@value": c.scope_note, "@language": "en"},
                "jpais:englishLabel": c.english_label,
                "jpais:status": c.status,
                "jpais:reviewStatus": c.review_status,
                "skos:altLabel": [{"@value": a, "@language": c.language} for a in c.alternative_labels],
                "jpais:sourceReference": [{"@id": f"jpais:{s}"} for s in c.source_references],
            }
            if c.legal_provision_references:
                node["jpais:legalProvision"] = c.legal_provision_references
            if c.narrower_concept_ids:
                node["skos:narrower"] = [{"@id": f"jpais:{n}"} for n in c.narrower_concept_ids]
            if c.broader_concept_ids:
                node["skos:broader"] = [{"@id": f"jpais:{b}"} for b in c.broader_concept_ids]
            if c.related_concept_ids:
                node["skos:related"] = [{"@id": f"jpais:{r}"} for r in c.related_concept_ids]
            graph.append(node)

        doc = {
            "@context": {
                "skos": "http://www.w3.org/2004/02/skos/core#",
                "jpais": "https://jpais-ijc.local/taxonomy/",
            },
            "note": (
                f"SKOS-inspired JSON-LD export, version {__version__} (not formally validated). "
                "Draft: every concept is pending human review."
            ),
            "@graph": graph,
        }
        out_path.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
        self._record_export("jsonld", out_path, len(concepts))
        return out_path

    def export_turtle(self, out_path: Path) -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        concepts = self.manager.list_concepts()
        lines = [
            f"# SKOS-inspired RDF/Turtle export for JPAIS-IJC 04-legal-taxonomy, version {__version__}",
            "# Draft: every concept is pending human review. Not formally validated.",
            "@prefix skos: <http://www.w3.org/2004/02/skos/core#> .",
            "@prefix jpais: <https://jpais-ijc.local/taxonomy/> .",
            "",
        ]

        def q(text: str) -> str:
            return json.dumps(text, ensure_ascii=False)

        for c in concepts:
            props = [f"skos:inScheme jpais:{c.scheme_id}", f"skos:prefLabel {q(c.preferred_label)}@{c.language}"]
            props += [f"skos:altLabel {q(a)}@{c.language}" for a in c.alternative_labels]
            props += [f"skos:narrower jpais:{n}" for n in c.narrower_concept_ids]
            props += [f"skos:broader jpais:{b}" for b in c.broader_concept_ids]
            props += [f"skos:related jpais:{r}" for r in c.related_concept_ids]
            props += [
                f"skos:definition {q(c.definition)}@{c.language}",
                f"skos:scopeNote {q(c.scope_note)}@en",
                f"jpais:status {q(c.status)}",
                f"jpais:reviewStatus {q(c.review_status)}",
            ]
            props += [f"jpais:legalProvision {q(p)}" for p in c.legal_provision_references]
            lines.append(f"jpais:{c.concept_id} a skos:Concept ;\n    " + " ;\n    ".join(props) + " .\n")

        out_path.write_text("\n".join(lines), encoding="utf-8")
        self._record_export("ttl", out_path, len(concepts))
        return out_path

    def export_legal_sources(self, out_path: Path) -> Path:
        """Write the source registry with legal status and the number of linked concepts."""
        out_path.parent.mkdir(parents=True, exist_ok=True)
        rows = self.conn.execute(
            """
            SELECT ls.source_id, ls.document_identifier, COALESCE(ls.short_title, ls.source_title) AS title, ls.legal_status,
                   ls.replaced_by, ls.verification_status, ls.retrieval_date,
                   ls.source_url_or_path, COUNT(lsr.concept_id) AS linked_concepts
            FROM legal_sources ls
            LEFT JOIN legal_source_references lsr ON ls.source_id = lsr.source_id
            GROUP BY ls.source_id
            ORDER BY ls.source_id
            """
        ).fetchall()
        fieldnames = [
            "source_id", "document_identifier", "title", "legal_status", "replaced_by",
            "verification_status", "checked_at", "url", "linked_concepts",
        ]
        with out_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in rows:
                checked = r["verification_status"].endswith("CHECKED_BY_AI") or r["verification_status"] == "VERIFIED"
                url = r["source_url_or_path"] or ""
                writer.writerow({
                    **{k: r[k] for k in ("source_id", "document_identifier", "title", "legal_status",
                                         "verification_status", "linked_concepts")},
                    "replaced_by": r["replaced_by"] or "",
                    "checked_at": (r["retrieval_date"] or "") if checked else "",
                    "url": url if url.startswith("http") else "",
                })
        self._record_export("legal_sources", out_path, len(rows))
        return out_path
