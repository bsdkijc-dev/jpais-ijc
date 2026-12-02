# Graph Data Policy

## 1. Data Classification Tiers
Aligned with JPAIS-IJC Micro-Agent 001:
- `S0` — Synthetic (fictional records explicitly labelled `"SYNTHETIC — NOT AN OFFICIAL LEGAL RECORD"`).
- `P0` — Public Approved (cleared for public release and open graph export).
- `P1` — Public Source, Review Required (public source, pending privacy/quality clearance).
- `P2` — Internal (research/working data; blocked from public exports).
- `P3` — Confidential (blocked from graph exports).
- `P4` — Highly Restricted (prohibited from ingestion into public knowledge graph).

## 2. Privacy & Personal Data Protection
- Sensitive party identities, private addresses, phone numbers, and unredacted personal identifiers must **never** be copied into graph nodes.
- Use `PartyRole` (e.g., `Plaintiff`, `Defendant`, `Appellant`, `Respondent`) rather than personal names.
- Export pipelines (`src/graph_exporter.py`) enforce a hard gate blocking `P2`, `P3`, and `P4` records from public exports.

## 3. Document Storage Separation
- Full judgment PDFs and raw text files remain in `01-public-judgment-corpus/`.
- The knowledge graph stores only stable `source_document_id`, `source_hash` (SHA-256), and bounded `SourcePassage` references.
