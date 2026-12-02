"""6.6 Knowledge Graph Integrity Evaluator."""

from __future__ import annotations

from typing import Any

from src.core.models import DomainEvaluationResult, ErrorSeverity, EvaluationErrorItem
from src.evaluators.base import BaseEvaluator
from src.metrics.graph_metrics import compute_graph_metrics


class KnowledgeGraphEvaluator(BaseEvaluator):
    domain = "knowledge_graph"

    def validate_input(self, data: Any) -> None:
        if not isinstance(data, dict) or "nodes" not in data or "edges" not in data:
            raise ValueError("KnowledgeGraphEvaluator expects a dict with 'nodes' and 'edges'.")

    def evaluate(
        self,
        data: Any,
        source_reference: str = "synthetic_benchmark",
        adapter_mode: str = "synthetic_placeholder",
        is_synthetic: bool = True,
    ) -> DomainEvaluationResult:
        self.validate_input(data)
        nodes = data["nodes"]
        edges = data["edges"]
        metrics = compute_graph_metrics(nodes, edges)
        node_ids = {n.get("node_id") for n in nodes if n.get("node_id")}
        errors: list[EvaluationErrorItem] = []

        for e in edges:
            eid = e.get("edge_id", "UNKNOWN")
            if e.get("source_id") not in node_ids or e.get("target_id") not in node_ids:
                errors.append(
                    EvaluationErrorItem(
                        category_code="KG_BROKEN_REFERENCE",
                        domain=self.domain,
                        severity=ErrorSeverity.HIGH,
                        message=f"Edge {eid} references missing node ({e.get('source_id')} -> {e.get('target_id')}).",
                        record_id=eid,
                        source_reference=source_reference,
                    )
                )
            if not e.get("provenance_source"):
                errors.append(
                    EvaluationErrorItem(
                        category_code="KG_MISSING_PROVENANCE",
                        domain=self.domain,
                        severity=ErrorSeverity.HIGH,
                        message=f"Edge {eid} lacks source provenance.",
                        record_id=eid,
                        source_reference=source_reference,
                    )
                )
            if e.get("relation_type") == "BINDING_PRECEDENT_OVER":
                errors.append(
                    EvaluationErrorItem(
                        category_code="KG_UNSUPPORTED_PRECEDENT_INFERENCE",
                        domain=self.domain,
                        severity=ErrorSeverity.CRITICAL,
                        message=f"Edge {eid} asserts BINDING_PRECEDENT_OVER without legal authority basis.",
                        record_id=eid,
                        source_reference=source_reference,
                    )
                )

        return DomainEvaluationResult(
            domain=self.domain,
            is_synthetic=is_synthetic,
            metrics=metrics,
            details={"neo4j_live": False, "note": "Citation edges and centrality do not establish binding precedent."},
            errors=errors,
            provenance=self.make_provenance(data, source_reference, adapter_mode),
            summary=f"Evaluated {len(nodes)} nodes & {len(edges)} edges: node_integrity={metrics['node_integrity_rate']}, edge_integrity={metrics['relationship_integrity_rate']}.",
        )
