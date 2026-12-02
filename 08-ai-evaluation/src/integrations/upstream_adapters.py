"""Adapters for JPAIS-IJC upstream & sibling modules (001-007, 010)."""

from __future__ import annotations

from src.integrations.adapter_base import BaseUpstreamAdapter


class GovernancePolicyAdapter(BaseUpstreamAdapter):
    agent_name = "001-governance-and-standards"
    upstream_dirname = "00-governance-and-standards"


class CorpusAdapter(BaseUpstreamAdapter):
    agent_name = "002-public-judgment-corpus"
    upstream_dirname = "01-public-judgment-corpus"


class MetadataAdapter(BaseUpstreamAdapter):
    agent_name = "003-judgment-metadata"
    upstream_dirname = "02-judgment-metadata"


class AnnotationAdapter(BaseUpstreamAdapter):
    agent_name = "004-legal-annotation"
    upstream_dirname = "03-legal-annotation"


class TaxonomyAdapter(BaseUpstreamAdapter):
    agent_name = "005-legal-taxonomy"
    upstream_dirname = "04-legal-taxonomy"


class ClassificationAdapter(BaseUpstreamAdapter):
    agent_name = "006-case-classification"
    upstream_dirname = "05-case-classification"


class KnowledgeGraphAdapter(BaseUpstreamAdapter):
    agent_name = "007-legal-knowledge-graph"
    upstream_dirname = "06-legal-knowledge-graph"
    neo4j_status = "NOT_CONNECTED_SANDBOX"


class TransparencyAdapter(BaseUpstreamAdapter):
    agent_name = "010-judicial-transparency"
    upstream_dirname = "09-judicial-transparency"


def collect_integration_statuses() -> list[dict]:
    adapters = [
        GovernancePolicyAdapter(),
        CorpusAdapter(),
        MetadataAdapter(),
        AnnotationAdapter(),
        TaxonomyAdapter(),
        ClassificationAdapter(),
        KnowledgeGraphAdapter(),
        TransparencyAdapter(),
    ]
    return [a.status() for a in adapters]
