"""Loosely coupled read-only integration adapters for JPAIS-IJC Agents 001-010."""

from typing import Any, Dict, List


class BaseAgentAdapter:
    agent_id: str = "000"
    upstream_dir: str = ""

    def transform(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        raise NotImplementedError


class Agent001GovernanceAdapter(BaseAgentAdapter):
    agent_id = "001"
    upstream_dir = "00-governance-and-standards"

    def transform(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"id": r.get("judgment_id"), "tier": r.get("classification"), "watermark_ok": bool(r.get("watermark"))} for r in records]


class Agent002CorpusAdapter(BaseAgentAdapter):
    agent_id = "002"
    upstream_dir = "01-public-judgment-corpus"

    def transform(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"doc_id": r["judgment_id"], "case_id": r["case_id"], "text": r["text_body"], "tier": "S0_SYNTHETIC"} for r in records]


class Agent003MetadataAdapter(BaseAgentAdapter):
    agent_id = "003"
    upstream_dir = "02-judgment-metadata"

    def transform(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"meta_id": r["meta_id"], "raw": r["raw_noisy_record"], "expected": r["normalized_ground_truth"]} for r in records]


class Agent004AnnotationAdapter(BaseAgentAdapter):
    agent_id = "004"
    upstream_dir = "03-legal-annotation"

    def transform(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"ann_id": r["annotation_id"], "label": r["epistemic_label"], "verified_finding": r["is_verified_court_finding"]} for r in records]


class Agent005TaxonomyAdapter(BaseAgentAdapter):
    agent_id = "005"
    upstream_dir = "04-legal-taxonomy"

    def transform(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"skos:Concept": r["concept_id"], "skos:prefLabel": r["preferred_label"], "tag": r["concept_tag"]} for r in records]


class Agent006ClassificationAdapter(BaseAgentAdapter):
    agent_id = "006"
    upstream_dir = "05-case-classification"

    def transform(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"id": r["cls_id"], "split": r["split_name"], "y": r["primary_label"], "rare": r["is_rare_legal_aid_class"]} for r in records]


class Agent007KnowledgeGraphAdapter(BaseAgentAdapter):
    agent_id = "007"
    upstream_dir = "06-legal-knowledge-graph"

    def transform(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"graph_id": r["graph_id"], "node_count": len(r["nodes"]), "edge_count": len(r["edges"])} for r in records]


class Agent008MemoryAdapter(BaseAgentAdapter):
    agent_id = "008"
    upstream_dir = "07-sovereign-legal-memory"

    def transform(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"mem_id": r["memory_id"], "type": r["query_type"], "query": r["test_query"], "answer": r["expected_answer"]} for r in records]


class Agent009EvaluationAdapter(BaseAgentAdapter):
    agent_id = "009"
    upstream_dir = "08-ai-evaluation"

    def transform(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"eval_id": r.get("query_id") or r.get("claim_id"), "classification": "S0_SYNTHETIC"} for r in records]


class Agent010TransparencyAdapter(BaseAgentAdapter):
    agent_id = "010"
    upstream_dir = "09-judicial-transparency"

    def transform(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"trn_id": r["trn_id"], "artifact_type": r["artifact_type"], "state": r["approval_state"]} for r in records]


ADAPTER_REGISTRY = {
    "001": Agent001GovernanceAdapter(),
    "002": Agent002CorpusAdapter(),
    "003": Agent003MetadataAdapter(),
    "004": Agent004AnnotationAdapter(),
    "005": Agent005TaxonomyAdapter(),
    "006": Agent006ClassificationAdapter(),
    "007": Agent007KnowledgeGraphAdapter(),
    "008": Agent008MemoryAdapter(),
    "009": Agent009EvaluationAdapter(),
    "010": Agent010TransparencyAdapter(),
}
