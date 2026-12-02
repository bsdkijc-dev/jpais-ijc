"""Automated Knowledge Graph Quality Control Engine."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List

from src.duplicate_detector import detect_duplicates
from src.graph_manager import GraphBackend
from src.graph_schema import (
    ALLOWED_RELATIONSHIP_TYPES,
    REQUIRED_NODE_PROPERTIES,
    AssertionOrigin,
    DataClassification,
    FactCategory,
    VerificationStatus,
)
from src.temporal_manager import validate_temporal_interval


@dataclass
class ValidationFinding:
    severity: str  # BLOCKING_ERROR | WARNING | INFO
    rule_id: str
    entity_id: str
    message: str


def validate_graph(backend: GraphBackend) -> Dict[str, Any]:
    findings: List[ValidationFinding] = []
    nodes = backend.get_all_nodes()
    rels = backend.get_all_relationships()
    node_map = {n.node_id: n for n in nodes}

    # Connected node tracking for orphan check
    connected_ids = set()
    for r in rels:
        connected_ids.add(r.source_node_id)
        connected_ids.add(r.target_node_id)

    # Node checks
    for n in nodes:
        req_props = REQUIRED_NODE_PROPERTIES.get(n.node_type, [])
        for prop in req_props:
            if n.properties.get(prop) in (None, ""):
                findings.append(
                    ValidationFinding(
                        severity="BLOCKING_ERROR",
                        rule_id="MISSING_REQUIRED_PROPERTY",
                        entity_id=n.node_id,
                        message=f"{n.node_type} '{n.node_id}' missing required property '{prop}'.",
                    )
                )

        if n.node_type == "LegalProvision":
            if not validate_temporal_interval(
                n.properties.get("effective_from"), n.properties.get("effective_until")
            ):
                findings.append(
                    ValidationFinding(
                        severity="BLOCKING_ERROR",
                        rule_id="INVALID_TEMPORAL_INTERVAL",
                        entity_id=n.node_id,
                        message=f"LegalProvision '{n.node_id}' has effective_from > effective_until.",
                    )
                )

        if n.node_type == "FactualProposition":
            if (
                n.properties.get("fact_category") == FactCategory.JUDICIALLY_ESTABLISHED.value
                and n.properties.get("assertion_origin") == AssertionOrigin.AI_SUGGESTED.value
            ):
                findings.append(
                    ValidationFinding(
                        severity="BLOCKING_ERROR",
                        rule_id="UNVERIFIED_JUDICIAL_FACT",
                        entity_id=n.node_id,
                        message=f"FactualProposition '{n.node_id}' cannot be JUDICIALLY_ESTABLISHED from AI_SUGGESTED origin.",
                    )
                )

        if n.node_type == "SourcePassage":
            if not n.properties.get("source_integrity_status"):
                findings.append(
                    ValidationFinding(
                        severity="WARNING",
                        rule_id="MISSING_SOURCE_INTEGRITY",
                        entity_id=n.node_id,
                        message=f"SourcePassage '{n.node_id}' missing source_integrity_status.",
                    )
                )

        if n.data_classification in {DataClassification.P3, DataClassification.P4}:
            findings.append(
                ValidationFinding(
                    severity="BLOCKING_ERROR",
                    rule_id="RESTRICTED_DATA_IN_GRAPH",
                    entity_id=n.node_id,
                    message=f"Restricted classification '{n.data_classification.value}' must not be ingested into public graph.",
                )
            )

        if n.node_id not in connected_ids:
            sev = "INFO" if n.node_type == "TaxonomyConcept" else "WARNING"
            findings.append(
                ValidationFinding(
                    severity=sev,
                    rule_id="ORPHAN_NODE",
                    entity_id=n.node_id,
                    message=f"Node '{n.node_id}' ({n.node_type}) has no relationships.",
                )
            )

    # Relationship checks
    for r in rels:
        if r.relationship_type not in ALLOWED_RELATIONSHIP_TYPES:
            findings.append(
                ValidationFinding(
                    severity="BLOCKING_ERROR",
                    rule_id="INVALID_RELATIONSHIP_TYPE",
                    entity_id=r.relationship_id,
                    message=f"Unsupported relationship type '{r.relationship_type}'.",
                )
            )
        if r.source_node_id not in node_map or r.target_node_id not in node_map:
            findings.append(
                ValidationFinding(
                    severity="BLOCKING_ERROR",
                    rule_id="BROKEN_REFERENCE",
                    entity_id=r.relationship_id,
                    message=f"Relationship '{r.relationship_id}' references missing node(s).",
                )
            )
        if not r.source_document_id or not r.source_hash:
            findings.append(
                ValidationFinding(
                    severity="BLOCKING_ERROR",
                    rule_id="MISSING_PROVENANCE",
                    entity_id=r.relationship_id,
                    message=f"Relationship '{r.relationship_id}' missing source_document_id or source_hash.",
                )
            )
        if (
            r.assertion_origin == AssertionOrigin.AI_SUGGESTED
            and r.verification_status == VerificationStatus.VERIFIED
        ):
            findings.append(
                ValidationFinding(
                    severity="BLOCKING_ERROR",
                    rule_id="AI_MARKED_VERIFIED",
                    entity_id=r.relationship_id,
                    message=f"AI_SUGGESTED relationship '{r.relationship_id}' improperly marked VERIFIED.",
                )
            )
        if not validate_temporal_interval(r.valid_from, r.valid_until):
            findings.append(
                ValidationFinding(
                    severity="BLOCKING_ERROR",
                    rule_id="INVALID_RELATIONSHIP_TEMPORAL_INTERVAL",
                    entity_id=r.relationship_id,
                    message=f"Relationship '{r.relationship_id}' has valid_from > valid_until.",
                )
            )
        if r.source_passage_id and r.source_passage_id not in node_map:
            findings.append(
                ValidationFinding(
                    severity="WARNING",
                    rule_id="MISSING_SOURCE_PASSAGE_NODE",
                    entity_id=r.relationship_id,
                    message=f"Relationship '{r.relationship_id}' references missing SourcePassage '{r.source_passage_id}'.",
                )
            )

    # Duplicate checks
    dups = detect_duplicates(backend)
    for dj in dups["duplicate_judgments"]:
        findings.append(
            ValidationFinding(
                severity="BLOCKING_ERROR",
                rule_id="DUPLICATE_JUDGMENT",
                entity_id=",".join(dj["node_ids"]),
                message=f"Duplicate judgments for ({dj['court_id']}, {dj['case_number']}).",
            )
        )
    for dr in dups["duplicate_relationships"]:
        findings.append(
            ValidationFinding(
                severity="WARNING",
                rule_id="DUPLICATE_RELATIONSHIP",
                entity_id=",".join(dr["relationship_ids"]),
                message=f"Duplicate relationship signature {dr['relationship_type']} ({dr['source_node_id']} -> {dr['target_node_id']}).",
            )
        )
    for sl in dups["similar_label_candidates"]:
        findings.append(
            ValidationFinding(
                severity="INFO",
                rule_id="SIMILAR_LABEL_CANDIDATE",
                entity_id=",".join(sl["node_ids"]),
                message=f"Nodes share normalized label '{sl['normalized_label']}'; human review required before merging.",
            )
        )

    blocking = [f for f in findings if f.severity == "BLOCKING_ERROR"]
    warnings = [f for f in findings if f.severity == "WARNING"]
    infos = [f for f in findings if f.severity == "INFO"]

    # Documented quality score formula (see governance/graph-quality-policy.md)
    warning_penalty = min(30.0, len(warnings) * 2.0)
    blocking_penalty = len(blocking) * 10.0
    quality_score = max(0.0, 100.0 - blocking_penalty - warning_penalty)

    return {
        "total_nodes": len(nodes),
        "total_relationships": len(rels),
        "blocking_errors_count": len(blocking),
        "warnings_count": len(warnings),
        "info_count": len(infos),
        "quality_score": round(quality_score, 2),
        "release_gate": "PASS" if len(blocking) == 0 else "FAIL",
        "findings": [asdict(f) for f in findings],
    }
