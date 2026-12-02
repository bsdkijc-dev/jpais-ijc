"""Automated report generator for inventory, quality, provenance, and relationship coverage."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from src.graph_analytics import compute_graph_analytics
from src.graph_manager import GraphBackend
from src.graph_validator import validate_graph
from src.provenance_manager import audit_provenance


def generate_all_reports(backend: GraphBackend, reports_dir: str | Path) -> Dict[str, str]:
    out = Path(reports_dir)
    out.mkdir(parents=True, exist_ok=True)

    analytics = compute_graph_analytics(backend)
    validation = validate_graph(backend)
    prov = audit_provenance(backend)

    # 1. graph-inventory.md
    inv_lines = [
        "# Graph Inventory Report",
        "",
        f"- **Total Nodes:** {validation['total_nodes']}",
        f"- **Total Relationships:** {validation['total_relationships']}",
        f"- **Connected Components:** {analytics['connected_components_count']}",
        "",
        "## Node Counts by Type",
        "| Node Type | Count |",
        "| :--- | ---: |",
    ]
    for k, v in sorted(analytics["node_counts_by_type"].items()):
        inv_lines.append(f"| `{k}` | {v} |")
    inv_path = out / "graph-inventory.md"
    inv_path.write_text("\n".join(inv_lines) + "\n", encoding="utf-8")

    # 2. graph-quality-report.md
    qual_lines = [
        "# Graph Quality Report",
        "",
        f"- **Quality Score:** {validation['quality_score']} / 100.0",
        f"- **Release Gate:** {validation['release_gate']}",
        f"- **Blocking Errors:** {validation['blocking_errors_count']}",
        f"- **Warnings:** {validation['warnings_count']}",
        f"- **Informational Findings:** {validation['info_count']}",
        "",
        "## Findings",
    ]
    if not validation["findings"]:
        qual_lines.append("No validation issues detected.")
    else:
        for f in validation["findings"]:
            qual_lines.append(f"- **[{f['severity']}]** `{f['rule_id']}` ({f['entity_id']}): {f['message']}")
    qual_path = out / "graph-quality-report.md"
    qual_path.write_text("\n".join(qual_lines) + "\n", encoding="utf-8")

    # 3. provenance-report.md
    prov_lines = [
        "# Graph Provenance Report",
        "",
        f"- **Total Relationships:** {prov['total_relationships']}",
        f"- **SourcePassage Nodes:** {prov['source_passage_count']}",
        f"- **Missing Hash/Doc:** {len(prov['missing_hash_or_doc'])}",
        f"- **Broken Passage Refs:** {len(prov['broken_passage_refs'])}",
        f"- **Unverified / Pending Review Relationships:** {prov['unverified_count']}",
        f"- **AI-Suggested Relationships:** {prov['ai_suggested_count']}",
    ]
    prov_path = out / "provenance-report.md"
    prov_path.write_text("\n".join(prov_lines) + "\n", encoding="utf-8")

    # 4. relationship-coverage.md
    rel_lines = [
        "# Relationship Coverage Report",
        "",
        "| Relationship Type | Count |",
        "| :--- | ---: |",
    ]
    for k, v in sorted(analytics["relationship_counts_by_type"].items()):
        rel_lines.append(f"| `{k}` | {v} |")
    rel_path = out / "relationship-coverage.md"
    rel_path.write_text("\n".join(rel_lines) + "\n", encoding="utf-8")

    return {
        "inventory": str(inv_path),
        "quality": str(qual_path),
        "provenance": str(prov_path),
        "relationship_coverage": str(rel_path),
    }
