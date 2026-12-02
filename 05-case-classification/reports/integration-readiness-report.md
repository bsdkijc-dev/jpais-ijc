# Integration Readiness Report (`05-case-classification`)

**Date:** 2026-12-02  

| Target Module | Direction | Interface | Status |
|---|---|---|---|
| `00-governance-and-standards/` | Upstream | `governance/*.md` | `COMPATIBILITY_FALLBACK` (upstream missing) |
| `01-public-judgment-corpus/` | Upstream | `interfaces/upstream_compatibility.py` | `COMPATIBILITY_FALLBACK` (upstream missing) |
| `02-judgment-metadata/` | Upstream | `adapt_judgment_payload()` | `COMPATIBILITY_FALLBACK` (upstream missing) |
| `03-legal-annotation/` | Upstream | `annotations[]` adapter | `COMPATIBILITY_FALLBACK` (upstream missing) |
| `04-legal-taxonomy/` | Upstream | `TaxonomyResolver` | `COMPATIBILITY_FALLBACK` (upstream missing) |
| `06-legal-knowledge-graph/` | Downstream | `DownstreamExporter.export_knowledge_graph_triples()` | **READY** (`downstream_export_preview.json` verified) |
| `07-sovereign-legal-memory/` | Downstream | `DownstreamExporter.export_sovereign_memory_bundle()` | **READY** |
| `08-ai-evaluation/` | Downstream | `EvaluationEngine` JSON metrics & limitations | **READY** |
| `09-judicial-transparency/` | Downstream | Public-safe metadata + `is_synthetic` separation | **READY** |
| `10-synthetic-test-datasets/` | Sibling | `datasets/synthetic/pilot_judgments.json` | **READY** |
