"""Core taxonomy management engine for JPAIS-IJC 04-legal-taxonomy."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from .models import (
    ConceptModel,
    ConceptSchemeModel,
    LegalSourceModel,
    LegacyMappingModel,
    ProvenanceRecord,
    RelationshipModel,
)


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class TaxonomyManager:
    """Manages concepts, schemes, relationships, versions, reviews, and audit logs."""

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def log_audit(self, actor: str, action: str, target_id: str, details: Dict[str, Any]) -> None:
        self.conn.execute(
            """
            INSERT INTO taxonomy_audit_logs (event_timestamp, actor, action, target_id, details_json)
            VALUES (?, ?, ?, ?, ?)
            """,
            (utc_now(), actor, action, target_id, json.dumps(details, ensure_ascii=False)),
        )
        self.conn.commit()

    # --- Schemes & Sources ---

    def upsert_scheme(self, scheme: ConceptSchemeModel) -> None:
        self.conn.execute(
            """
            INSERT INTO concept_schemes (
                scheme_id, dimension_code, preferred_label, english_label,
                description, language, status, taxonomy_version
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(scheme_id) DO UPDATE SET
                dimension_code=excluded.dimension_code,
                preferred_label=excluded.preferred_label,
                english_label=excluded.english_label,
                description=excluded.description,
                language=excluded.language,
                status=excluded.status,
                taxonomy_version=excluded.taxonomy_version
            """,
            (
                scheme.scheme_id,
                scheme.dimension_code,
                scheme.preferred_label,
                scheme.english_label,
                scheme.description,
                scheme.language,
                scheme.status,
                scheme.taxonomy_version,
            ),
        )
        self.conn.commit()

    def upsert_legal_source(self, source: LegalSourceModel) -> None:
        self.conn.execute(
            """
            INSERT INTO legal_sources (
                source_id, source_title, issuing_institution, document_identifier,
                publication_date, relevant_article_or_page, source_url_or_path,
                retrieval_date, integrity_hash, verification_status, reviewer_decision,
                legal_status, replaced_by, short_title
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(source_id) DO UPDATE SET
                source_title=excluded.source_title,
                issuing_institution=excluded.issuing_institution,
                document_identifier=excluded.document_identifier,
                publication_date=excluded.publication_date,
                relevant_article_or_page=excluded.relevant_article_or_page,
                source_url_or_path=excluded.source_url_or_path,
                retrieval_date=excluded.retrieval_date,
                integrity_hash=excluded.integrity_hash,
                verification_status=excluded.verification_status,
                reviewer_decision=excluded.reviewer_decision,
                legal_status=excluded.legal_status,
                replaced_by=excluded.replaced_by,
                short_title=excluded.short_title
            """,
            (
                source.source_id,
                source.source_title,
                source.issuing_institution,
                source.document_identifier,
                source.publication_date,
                source.relevant_article_or_page,
                source.source_url_or_path,
                source.retrieval_date,
                source.integrity_hash,
                source.verification_status,
                source.reviewer_decision,
                source.legal_status,
                source.replaced_by,
                source.short_title,
            ),
        )
        self.conn.commit()

    # --- Concepts ---

    def create_concept(self, concept: ConceptModel, actor: str = "system") -> ConceptModel:
        now = utc_now()
        created_at = concept.created_at or now
        updated_at = concept.updated_at or now

        self.conn.execute(
            """
            INSERT INTO concepts (
                concept_id, scheme_id, preferred_label_id, preferred_label,
                english_label, domain, concept_type, language, valid_from,
                valid_until, taxonomy_version, status, confidence, review_status,
                is_synthetic, synthetic_notice, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                concept.concept_id,
                concept.scheme_id,
                concept.preferred_label_id,
                concept.preferred_label,
                concept.english_label,
                concept.domain,
                concept.concept_type,
                concept.language,
                concept.valid_from,
                concept.valid_until,
                concept.taxonomy_version,
                concept.status,
                concept.confidence,
                concept.review_status,
                1 if concept.is_synthetic else 0,
                concept.synthetic_notice,
                created_at,
                updated_at,
            ),
        )

        # Labels
        self.conn.execute(
            """
            INSERT OR IGNORE INTO concept_labels (concept_id, label_type, language, label_text)
            VALUES (?, 'PREF', ?, ?)
            """,
            (concept.concept_id, concept.language, concept.preferred_label),
        )
        if concept.english_label:
            self.conn.execute(
                """
                INSERT OR IGNORE INTO concept_labels (concept_id, label_type, language, label_text)
                VALUES (?, 'EN_PREF', 'en', ?)
                """,
                (concept.concept_id, concept.english_label),
            )
        for alt in concept.alternative_labels:
            self.conn.execute(
                """
                INSERT OR IGNORE INTO concept_labels (concept_id, label_type, language, label_text)
                VALUES (?, 'ALT', ?, ?)
                """,
                (concept.concept_id, concept.language, alt),
            )

        # Definition
        self.conn.execute(
            """
            INSERT OR REPLACE INTO concept_definitions (concept_id, language, definition, scope_note)
            VALUES (?, ?, ?, ?)
            """,
            (concept.concept_id, concept.language, concept.definition, concept.scope_note),
        )

        # Sources & Provisions
        for src_id in concept.source_references:
            exists = self.conn.execute(
                "SELECT 1 FROM legal_sources WHERE source_id = ?", (src_id,)
            ).fetchone()
            if exists:
                self.conn.execute(
                    "INSERT OR IGNORE INTO legal_source_references (concept_id, source_id) VALUES (?, ?)",
                    (concept.concept_id, src_id),
                )
        for prov_ref in concept.legal_provision_references:
            self.conn.execute(
                "INSERT OR IGNORE INTO legal_provision_references (concept_id, provision_ref) VALUES (?, ?)",
                (concept.concept_id, prov_ref),
            )
        for prov in concept.provenance:
            self.conn.execute(
                """
                INSERT INTO concept_provenance (concept_id, source_id, verification_status, recorded_by, recorded_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    concept.concept_id,
                    prov.source_id,
                    prov.verification_status,
                    prov.recorded_by,
                    prov.recorded_at or now,
                ),
            )

        # Initial version record
        self.conn.execute(
            """
            INSERT INTO concept_versions (
                concept_id, concept_version, effective_from, effective_until,
                change_type, previous_version, successor_concept,
                change_description, source_reference, review_status, recorded_at
            ) VALUES (?, ?, ?, ?, 'INITIAL_CREATION', NULL, NULL, ?, ?, ?, ?)
            """,
            (
                concept.concept_id,
                concept.taxonomy_version,
                concept.valid_from,
                concept.valid_until,
                f"Initial creation of concept {concept.preferred_label}",
                ",".join(concept.source_references) if concept.source_references else None,
                concept.review_status,
                now,
            ),
        )

        self.conn.commit()
        self.log_audit(actor, "CREATE_CONCEPT", concept.concept_id, {"preferred_label": concept.preferred_label})
        return self.get_concept(concept.concept_id)  # type: ignore

    def get_concept(self, concept_id: str) -> Optional[ConceptModel]:
        row = self.conn.execute(
            "SELECT * FROM concepts WHERE concept_id = ?", (concept_id,)
        ).fetchone()
        if not row:
            return None

        alt_rows = self.conn.execute(
            "SELECT label_text FROM concept_labels WHERE concept_id = ? AND label_type = 'ALT'",
            (concept_id,),
        ).fetchall()
        def_row = self.conn.execute(
            "SELECT definition, scope_note FROM concept_definitions WHERE concept_id = ? AND language = ?",
            (concept_id, row["language"]),
        ).fetchone()
        src_rows = self.conn.execute(
            "SELECT source_id FROM legal_source_references WHERE concept_id = ? ORDER BY rowid",
            (concept_id,),
        ).fetchall()
        prov_ref_rows = self.conn.execute(
            "SELECT provision_ref FROM legal_provision_references WHERE concept_id = ? ORDER BY rowid",
            (concept_id,),
        ).fetchall()
        prov_rows = self.conn.execute(
            "SELECT source_id, verification_status, recorded_by, recorded_at FROM concept_provenance WHERE concept_id = ?",
            (concept_id,),
        ).fetchall()

        broader_rows = self.conn.execute(
            "SELECT target_concept_id FROM concept_relationships WHERE source_concept_id = ? AND relationship_type = 'BROADER'",
            (concept_id,),
        ).fetchall()
        narrower_rows = self.conn.execute(
            "SELECT source_concept_id FROM concept_relationships WHERE target_concept_id = ? AND relationship_type = 'BROADER'",
            (concept_id,),
        ).fetchall()
        related_rows = self.conn.execute(
            """
            SELECT target_concept_id AS cid FROM concept_relationships WHERE source_concept_id = ? AND relationship_type = 'RELATED'
            UNION
            SELECT source_concept_id AS cid FROM concept_relationships WHERE target_concept_id = ? AND relationship_type = 'RELATED'
            """,
            (concept_id, concept_id),
        ).fetchall()

        return ConceptModel(
            concept_id=row["concept_id"],
            scheme_id=row["scheme_id"],
            preferred_label_id=row["preferred_label_id"],
            preferred_label=row["preferred_label"],
            english_label=row["english_label"],
            alternative_labels=[r["label_text"] for r in alt_rows],
            definition=def_row["definition"] if def_row else "",
            scope_note=def_row["scope_note"] if def_row else "",
            domain=row["domain"],
            concept_type=row["concept_type"],
            broader_concept_ids=[r["target_concept_id"] for r in broader_rows],
            narrower_concept_ids=[r["source_concept_id"] for r in narrower_rows],
            related_concept_ids=[r["cid"] for r in related_rows],
            source_references=[r["source_id"] for r in src_rows],
            legal_provision_references=[r["provision_ref"] for r in prov_ref_rows],
            language=row["language"],
            valid_from=row["valid_from"],
            valid_until=row["valid_until"],
            taxonomy_version=row["taxonomy_version"],
            status=row["status"],
            confidence=row["confidence"],
            review_status=row["review_status"],
            is_synthetic=bool(row["is_synthetic"]),
            synthetic_notice=row["synthetic_notice"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            provenance=[
                ProvenanceRecord(
                    source_id=r["source_id"],
                    verification_status=r["verification_status"],
                    recorded_by=r["recorded_by"],
                    recorded_at=r["recorded_at"],
                )
                for r in prov_rows
            ],
        )

    def list_concepts(self, scheme_id: Optional[str] = None) -> List[ConceptModel]:
        if scheme_id:
            rows = self.conn.execute(
                "SELECT concept_id FROM concepts WHERE scheme_id = ? ORDER BY concept_id",
                (scheme_id,),
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT concept_id FROM concepts ORDER BY concept_id"
            ).fetchall()
        return [c for r in rows if (c := self.get_concept(r["concept_id"])) is not None]

    def update_concept(
        self,
        concept_id: str,
        preferred_label: Optional[str] = None,
        definition: Optional[str] = None,
        new_version: str = "1.0.1",
        change_type: str = "DEFINITION_AMENDMENT",
        change_description: str = "Concept updated",
        actor: str = "system",
    ) -> ConceptModel:
        existing = self.get_concept(concept_id)
        if not existing:
            raise ValueError(f"Concept not found: {concept_id}")

        now = utc_now()
        prev_version = existing.taxonomy_version

        if preferred_label is not None:
            self.conn.execute(
                "UPDATE concepts SET preferred_label = ?, taxonomy_version = ?, updated_at = ? WHERE concept_id = ?",
                (preferred_label, new_version, now, concept_id),
            )
            self.conn.execute(
                "INSERT OR IGNORE INTO concept_labels (concept_id, label_type, language, label_text) VALUES (?, 'ALT', ?, ?)",
                (concept_id, existing.language, existing.preferred_label),
            )
        else:
            self.conn.execute(
                "UPDATE concepts SET taxonomy_version = ?, updated_at = ? WHERE concept_id = ?",
                (new_version, now, concept_id),
            )

        if definition is not None:
            self.conn.execute(
                "UPDATE concept_definitions SET definition = ? WHERE concept_id = ? AND language = ?",
                (definition, concept_id, existing.language),
            )

        self.conn.execute(
            """
            INSERT INTO concept_versions (
                concept_id, concept_version, effective_from, effective_until,
                change_type, previous_version, successor_concept,
                change_description, source_reference, review_status, recorded_at
            ) VALUES (?, ?, ?, ?, ?, ?, NULL, ?, ?, ?, ?)
            """,
            (
                concept_id,
                new_version,
                existing.valid_from,
                existing.valid_until,
                change_type,
                prev_version,
                change_description,
                ",".join(existing.source_references) if existing.source_references else None,
                existing.review_status,
                now,
            ),
        )
        self.conn.commit()
        self.log_audit(actor, "UPDATE_CONCEPT", concept_id, {"new_version": new_version, "change_type": change_type})
        return self.get_concept(concept_id)  # type: ignore

    # --- Relationships ---

    def add_relationship(self, rel: RelationshipModel, actor: str = "system") -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO concept_relationships (
                relationship_id, source_concept_id, target_concept_id,
                relationship_type, rationale, status
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                rel.relationship_id,
                rel.source_concept_id,
                rel.target_concept_id,
                rel.relationship_type,
                rel.rationale,
                rel.status,
            ),
        )
        self.conn.commit()
        self.log_audit(actor, "ADD_RELATIONSHIP", rel.relationship_id, rel.model_dump())

    # --- Lookup, Navigation & Duplicate Detection ---

    def resolve_label(self, query_label: str) -> List[ConceptModel]:
        q = query_label.strip().lower()
        rows = self.conn.execute(
            "SELECT DISTINCT concept_id FROM concept_labels WHERE LOWER(label_text) = ?",
            (q,),
        ).fetchall()
        return [c for r in rows if (c := self.get_concept(r["concept_id"])) is not None]

    def get_ancestors(self, concept_id: str) -> List[str]:
        visited: List[str] = []
        stack = [concept_id]
        seen = {concept_id}
        while stack:
            curr = stack.pop()
            rows = self.conn.execute(
                "SELECT target_concept_id FROM concept_relationships WHERE source_concept_id = ? AND relationship_type = 'BROADER'",
                (curr,),
            ).fetchall()
            for r in rows:
                nxt = r["target_concept_id"]
                if nxt not in seen:
                    seen.add(nxt)
                    visited.append(nxt)
                    stack.append(nxt)
        return visited

    def find_duplicate_label_candidates(self) -> List[Dict[str, Any]]:
        rows = self.conn.execute(
            """
            SELECT LOWER(label_text) AS norm_label, COUNT(DISTINCT concept_id) AS cnt,
                   GROUP_CONCAT(DISTINCT concept_id) AS concept_ids
            FROM concept_labels
            GROUP BY LOWER(label_text)
            HAVING cnt > 1
            """
        ).fetchall()
        return [dict(r) for r in rows]

    # --- Human Governance Workflow ---

    def record_human_review(
        self,
        concept_id: str,
        reviewer_role: str,
        decision: str,
        rationale: str,
        source_examined: Optional[str] = None,
    ) -> ConceptModel:
        concept = self.get_concept(concept_id)
        if not concept:
            raise ValueError(f"Concept not found: {concept_id}")

        if decision == "APPROVE":
            # Enforce verified provenance gate before approval
            prov_rows = self.conn.execute(
                """
                SELECT ls.verification_status
                FROM legal_source_references lsr
                JOIN legal_sources ls ON lsr.source_id = ls.source_id
                WHERE lsr.concept_id = ?
                """,
                (concept_id,),
            ).fetchall()
            if not prov_rows or not any(r["verification_status"] == "VERIFIED" for r in prov_rows):
                raise ValueError(
                    f"Cannot approve {concept_id}: requires at least one VERIFIED legal source."
                )
            new_status = "APPROVED"
            new_review = "APPROVED_BY_HUMAN"
        elif decision == "REJECT":
            new_status = "WITHDRAWN"
            new_review = "REJECTED"
        else:
            new_status = "UNDER_REVIEW"
            new_review = "NEEDS_LEGAL_REVIEW"

        now = utc_now()
        self.conn.execute(
            """
            INSERT INTO taxonomy_reviews (
                concept_id, reviewer_role, review_date, decision,
                rationale, source_examined, previous_status, new_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                concept_id,
                reviewer_role,
                now,
                decision,
                rationale,
                source_examined,
                concept.status,
                new_status,
            ),
        )
        self.conn.execute(
            "UPDATE concepts SET status = ?, review_status = ?, updated_at = ? WHERE concept_id = ?",
            (new_status, new_review, now, concept_id),
        )
        self.conn.commit()
        self.log_audit(reviewer_role, "HUMAN_REVIEW", concept_id, {"decision": decision, "new_status": new_status})
        return self.get_concept(concept_id)  # type: ignore

    # --- Integration Links ---

    def link_metadata(
        self, metadata_record_id: str, metadata_field: str, concept_id: str, confidence: float = 0.0
    ) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO metadata_taxonomy_links (
                metadata_record_id, metadata_field, concept_id, mapping_confidence, review_status
            ) VALUES (?, ?, ?, ?, 'PENDING_HUMAN_REVIEW')
            """,
            (metadata_record_id, metadata_field, concept_id, confidence),
        )
        self.conn.commit()

    def link_annotation(
        self, annotation_id: str, annotation_label: str, concept_id: str, mapping_type: str = "EXACT_MATCH"
    ) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO annotation_taxonomy_links (
                annotation_id, annotation_label, concept_id, mapping_type, review_status
            ) VALUES (?, ?, ?, ?, 'PENDING_HUMAN_REVIEW')
            """,
            (annotation_id, annotation_label, concept_id, mapping_type),
        )
        self.conn.commit()

    # --- Repository Loader ---

    def load_repository_seed(self, base_dir: Path) -> Dict[str, int]:
        counts = {"schemes": 0, "sources": 0, "concepts": 0, "relationships": 0, "mappings": 0}

        for scheme_file in sorted((base_dir / "schemes").glob("*/scheme.yaml")):
            data = yaml.safe_load(scheme_file.read_text(encoding="utf-8"))
            self.upsert_scheme(ConceptSchemeModel(**data))
            counts["schemes"] += 1

        src_file = base_dir / "sources" / "source-registry.yaml"
        if src_file.exists():
            src_data = yaml.safe_load(src_file.read_text(encoding="utf-8"))
            for s in src_data.get("sources", []):
                self.upsert_legal_source(LegalSourceModel(**s))
                counts["sources"] += 1

        for cfile in [
            base_dir / "data" / "concepts" / "initial_concepts.yaml",
            base_dir / "data" / "synthetic-examples" / "synthetic_examples.yaml",
        ]:
            if cfile.exists():
                cdata = yaml.safe_load(cfile.read_text(encoding="utf-8"))
                for c in cdata.get("concepts", []):
                    self.create_concept(ConceptModel(**c), actor="initialise_taxonomy")
                    counts["concepts"] += 1

        rfile = base_dir / "data" / "relationships" / "initial_relationships.yaml"
        if rfile.exists():
            rdata = yaml.safe_load(rfile.read_text(encoding="utf-8"))
            for r in rdata.get("relationships", []):
                self.add_relationship(RelationshipModel(**r), actor="initialise_taxonomy")
                counts["relationships"] += 1

        mfile = base_dir / "mappings" / "legacy-mappings" / "proposed_legacy_mappings.yaml"
        if mfile.exists():
            mdata = yaml.safe_load(mfile.read_text(encoding="utf-8"))
            for m in mdata.get("mappings", []):
                lm = LegacyMappingModel(**m)
                self.conn.execute(
                    """
                    INSERT OR REPLACE INTO taxonomy_mappings (
                        legacy_record_id, legacy_label, legacy_source, proposed_concept_id,
                        mapping_type, mapping_rationale, mapping_confidence,
                        source_reference, review_status, reviewer, review_date
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        lm.legacy_record_id,
                        lm.legacy_label,
                        lm.legacy_source,
                        lm.proposed_concept_id,
                        lm.mapping_type,
                        lm.mapping_rationale,
                        lm.mapping_confidence,
                        lm.source_reference,
                        lm.review_status,
                        lm.reviewer,
                        lm.review_date,
                    ),
                )
                counts["mappings"] += 1
            self.conn.commit()

        return counts
