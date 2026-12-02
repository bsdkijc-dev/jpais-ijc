"""Graph Export and Interoperability (JSON, CSV, GraphML, RDF/Turtle, JSON-LD) with privacy gate."""

from __future__ import annotations

import csv
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Set
from xml.sax.saxutils import escape

from src import __version__
from src.graph_manager import GraphBackend
from src.graph_schema import DataClassification, GraphNode, GraphRelationship, utc_now_iso

RESTRICTED_FOR_PUBLIC_EXPORT = {DataClassification.P2, DataClassification.P3, DataClassification.P4}


def _filter_exportable(
    nodes: List[GraphNode],
    rels: List[GraphRelationship],
    public_only: bool = True,
) -> tuple[List[GraphNode], List[GraphRelationship]]:
    if not public_only:
        return nodes, rels
    allowed_nodes = [n for n in nodes if n.data_classification not in RESTRICTED_FOR_PUBLIC_EXPORT]
    allowed_ids: Set[str] = {n.node_id for n in allowed_nodes}
    allowed_rels = [
        r for r in rels if r.source_node_id in allowed_ids and r.target_node_id in allowed_ids
    ]
    return allowed_nodes, allowed_rels


def export_graph(
    backend: GraphBackend,
    output_dir: str | Path,
    fmt: str = "json",
    public_only: bool = True,
    release_approval_status: str = "PENDING_HUMAN_REVIEW",
    dataset_classification: str = "S0",
) -> Dict[str, Any]:
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    nodes, rels = _filter_exportable(
        backend.get_all_nodes(),
        backend.get_all_relationships(),
        public_only=public_only,
    )

    fmt_lower = fmt.lower()
    exported_files: List[str] = []

    if fmt_lower == "json":
        target = out_path / "knowledge_graph.json"
        payload = {
            "schema_version": __version__,
            "exported_at": utc_now_iso(),
            "nodes": [n.model_dump() if hasattr(n, 'model_dump') else n.dict() for n in nodes],
            "relationships": [r.model_dump() if hasattr(r, 'model_dump') else r.dict() for r in rels],
        }
        target.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        exported_files.append(str(target))

    elif fmt_lower == "csv":
        nodes_csv = out_path / "nodes.csv"
        rels_csv = out_path / "relationships.csv"
        with open(nodes_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f, fieldnames=["node_id", "node_type", "data_classification", "properties_json", "created_at"]
            )
            writer.writeheader()
            for n in nodes:
                writer.writerow(
                    {
                        "node_id": n.node_id,
                        "node_type": n.node_type,
                        "data_classification": n.data_classification.value,
                        "properties_json": json.dumps(n.properties, ensure_ascii=False),
                        "created_at": n.created_at,
                    }
                )
        with open(rels_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "relationship_id",
                    "relationship_type",
                    "source_node_id",
                    "target_node_id",
                    "source_passage_id",
                    "source_document_id",
                    "source_hash",
                    "assertion_origin",
                    "verification_status",
                    "confidence_score",
                    "created_at",
                ],
            )
            writer.writeheader()
            for r in rels:
                writer.writerow(
                    {
                        "relationship_id": r.relationship_id,
                        "relationship_type": r.relationship_type,
                        "source_node_id": r.source_node_id,
                        "target_node_id": r.target_node_id,
                        "source_passage_id": r.source_passage_id or "",
                        "source_document_id": r.source_document_id,
                        "source_hash": r.source_hash,
                        "assertion_origin": r.assertion_origin.value,
                        "verification_status": r.verification_status.value,
                        "confidence_score": r.confidence_score,
                        "created_at": r.created_at,
                    }
                )
        exported_files.extend([str(nodes_csv), str(rels_csv)])

    elif fmt_lower == "graphml":
        target = out_path / "knowledge_graph.graphml"
        root = ET.Element("graphml", xmlns="http://graphml.graphdrawing.org/xmlns")
        k1 = ET.SubElement(root, "key", id="d0", **{"for": "node", "attr.name": "node_type", "attr.type": "string"})
        k2 = ET.SubElement(root, "key", id="d1", **{"for": "edge", "attr.name": "relationship_type", "attr.type": "string"})
        _ = (k1, k2)
        graph_el = ET.SubElement(root, "graph", id="jpais_ijc_kg", edgedefault="directed")
        for n in nodes:
            n_el = ET.SubElement(graph_el, "node", id=n.node_id)
            d_el = ET.SubElement(n_el, "data", key="d0")
            d_el.text = n.node_type
        for r in rels:
            e_el = ET.SubElement(
                graph_el, "edge", id=r.relationship_id, source=r.source_node_id, target=r.target_node_id
            )
            d_el = ET.SubElement(e_el, "data", key="d1")
            d_el.text = r.relationship_type
        ET.ElementTree(root).write(target, encoding="utf-8", xml_declaration=True)
        exported_files.append(str(target))

    elif fmt_lower in {"rdf", "turtle", "ttl"}:
        target = out_path / "knowledge_graph.ttl"
        lines = [
            "@prefix jpais: <https://jpais-ijc.local/ontology/> .",
            "@prefix res: <https://jpais-ijc.local/resource/> .",
            "@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .",
            "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
            "",
        ]
        for n in nodes:
            safe_id = n.node_id.replace(" ", "_")
            label = str(n.properties.get("preferred_label") or n.properties.get("case_number") or n.node_id)
            label_escaped = escape(label).replace('"', '\\"')
            lines.append(f'res:{safe_id} a jpais:{n.node_type} ; rdfs:label "{label_escaped}" .')
        lines.append("")
        for r in rels:
            s_id = r.source_node_id.replace(" ", "_")
            t_id = r.target_node_id.replace(" ", "_")
            lines.append(f"res:{s_id} jpais:{r.relationship_type} res:{t_id} .")
        target.write_text("\n".join(lines), encoding="utf-8")
        exported_files.append(str(target))

    elif fmt_lower == "jsonld":
        target = out_path / "knowledge_graph.jsonld"
        graph_items: List[Dict[str, Any]] = []
        for n in nodes:
            item = {"@id": f"urn:jpais:{n.node_id}", "@type": f"jpais:{n.node_type}"}
            item.update(n.properties)
            graph_items.append(item)
        payload = {
            "@context": {"jpais": "https://jpais-ijc.local/ontology/"},
            "@graph": graph_items,
        }
        target.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        exported_files.append(str(target))
    else:
        raise ValueError(f"Unsupported export format: {fmt}")

    manifest = {
        "schema_version": __version__,
        "export_timestamp": utc_now_iso(),
        "format": fmt_lower,
        "dataset_classification": dataset_classification,
        "public_only_filter": public_only,
        "node_count": len(nodes),
        "relationship_count": len(rels),
        "exported_files": exported_files,
        "release_approval_status": release_approval_status,
    }
    manifest_path = out_path / f"export_manifest_{fmt_lower}.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    manifest["manifest_path"] = str(manifest_path)
    return manifest
