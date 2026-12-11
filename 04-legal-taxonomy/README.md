# JPAIS-IJC `04-legal-taxonomy`

Version: `1.0.0`  
Institution: Indonesian Judicial College (IJC) — Judicial Policy and AI System (JPAIS-IJC)

A local-first, source-grounded, version-controlled, SKOS-inspired legal taxonomy system for Indonesian judicial decisions.

## Scope & Dimensional Separation

Ten independent concept schemes (`schemes/`):
- `A` — `JPAIS-SCHEME-LEGAL-DOMAIN` (Bidang Hukum)
- `B` — `JPAIS-SCHEME-CASE-TYPE` (Jenis Perkara)
- `C` — `JPAIS-SCHEME-LEGAL-ISSUE` (Isu Hukum)
- `D` — `JPAIS-SCHEME-LEGAL-PRINCIPLE` (Asas dan Doktrin Hukum)
- `E` — `JPAIS-SCHEME-LEGISLATION` (Peraturan Perundang-undangan)
- `F` — `JPAIS-SCHEME-PROCEDURAL-STAGE` (Tahap Beracara)
- `G` — `JPAIS-SCHEME-EVIDENCE-TYPE` (Jenis Alat Bukti)
- `H` — `JPAIS-SCHEME-JUDICIAL-REASONING` (Pertimbangan Hukum Hakim)
- `I` — `JPAIS-SCHEME-REMEDY-OUTCOME` (Amar Putusan dan Pemulihan)
- `J` — `JPAIS-SCHEME-COURT-JURISDICTION` (Lingkungan Peradilan dan Kompetensi)

Nine domain extension modules (`domains/`): `criminal`, `civil`, `religious`, `administrative`, `military`, `tax`, `commercial`, `competition`, `constitutional`.

## Quickstart (Offline)

```bash
python3 scripts/initialise_taxonomy.py
python3 scripts/validate_taxonomy.py
python3 scripts/import_legacy_data.py --dry-run
python3 scripts/export_taxonomy.py --format all
python3 scripts/generate_reports.py
pytest -q
```

Local human review console (bound strictly to localhost):

```bash
streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

## Integration Contracts (`05`–`10`)

- **Stable Identifiers:** `JPAIS-TAX-XXXXXX`
- **Exports:** `data/exports/taxonomy.{json,csv,yaml,jsonld,ttl}`
- **Proposed Neo4j Graph Model:** Nodes `(:LegalConcept)`, `(:LegalDomain)`, `(:LegalIssue)`, `(:LegalPrinciple)`, `(:LegalProvision)`, `(:CaseType)`, `(:ProceduralStage)`, `(:EvidenceType)`, `(:JudicialReasoning)`, `(:Remedy)`; Edges `BROADER_THAN`, `RELATED_TO`, `SUPPORTED_BY`, `REFERS_TO`, `CLASSIFIED_AS`, `USES_CONCEPT`.

## Governance & Dependency Status

Upstream modules `00-governance-and-standards/`, `01-public-judgment-corpus/`, `02-judgment-metadata/`, and `03-legal-annotation/` were not present in the build workspace. A proposed compatibility layer is documented in `governance/compatibility-layer.md`. All initial concepts carry `status: PROPOSED` and `review_status: PENDING_HUMAN_REVIEW`.
