# Changelog

All notable changes to `04-legal-taxonomy` are documented in this file.

## [1.1.0] - 2027-01-01

**The owner approved this release for publication on 2027-01-01. This is not a legal review: every concept is still PENDING_HUMAN_REVIEW.**

UU 20/2025 (new KUHAP) replaced UU 8/1981 on 2 January 2026. UU 1/2023 (new KUHP), as amended by UU 1/2026, took effect on the same day.

### Ten concepts moved away from UU 8/1981

| Concept | Name | New basis | Reason |
|---|---|---|---|
| 000001 | Hukum Pidana | UU 1/2023 seluruh undang-undang | Substantive criminal law: source is now the KUHP (UU 1/2023), not a procedural code |
| 000010 | Hukum Pidana Khusus | UU 1/2023 Buku Kedua Bab XXXV (mulai Pasal 598); UU 1/2023 Pasal 620 | Source is now the KUHP; definition no longer says "outside the KUHP", because Book Two Chapter XXXV now contains a chapter on special crimes |
| 000011 | Perkara Pidana Biasa | UU 20/2025 Pasal 200 sampai dengan Pasal 234 | UU 8/1981 replaced by UU 20/2025 |
| 000017 | Asas Praduga Tak Bersalah | UU 48/2009 Pasal 8 ayat (1); UU 20/2025 Pasal 91 | UU 8/1981 replaced by UU 20/2025; the main basis is UU 48/2009. No article that states the principle in general terms was found in UU 20/2025 |
| 000025 | Alat Bukti Sah | UU 20/2025 Pasal 235 ayat (1); KUHPerdata Pasal 1866 | UU 8/1981 replaced by UU 20/2025; the civil list (KUHPerdata) added because the concept is general |
| 000026 | Keterangan Saksi | UU 20/2025 Pasal 1 angka 47; UU 20/2025 Pasal 1 angka 48; UU 20/2025 Pasal 235 ayat (1) huruf a; UU 20/2025 Pasal 236; UU 20/2025 Pasal 237 | UU 8/1981 replaced by UU 20/2025; definition widened to match the new meaning of a witness |
| 000027 | Alat Bukti Surat | UU 20/2025 Pasal 235 ayat (1) huruf c; UU 20/2025 Pasal 239; KUHPerdata Pasal 1866; KUHPerdata Pasal 1867 | UU 8/1981 replaced by UU 20/2025 |
| 000028 | Keterangan Ahli | UU 20/2025 Pasal 1 angka 51; UU 20/2025 Pasal 1 angka 52; UU 20/2025 Pasal 235 ayat (1) huruf b; UU 20/2025 Pasal 238 | UU 8/1981 replaced by UU 20/2025 |
| 000029 | Penilaian Alat Bukti | UU 20/2025 Pasal 235 ayat (3) sampai dengan ayat (5); UU 20/2025 Pasal 237 ayat (5) | UU 8/1981 replaced by UU 20/2025; authenticity and lawful collection added to the definition |
| 000031 | Putusan Bebas | UU 20/2025 Pasal 244 ayat (2) | UU 8/1981 replaced by UU 20/2025; wording follows the new article: the criminal act, not the guilt, is unproven |

### Five evidence types added (UU 20/2025 Pasal 235 ayat (1) letters d to h)

- 000037 Keterangan Terdakwa (Defendant Statement)
- 000038 Barang Bukti (Physical Evidence (Exhibits))
- 000039 Bukti Elektronik (Electronic Evidence)
- 000040 Pengamatan Hakim (Judge's Own Observation)
- 000041 Alat Bukti Lain yang Sah (Other Lawfully Obtained Evidence)

### Other changes

- Article references for 14 more concepts; 29 of 43 concepts now name a legal basis.
- 000024 Peninjauan Kembali: English label changed from "Judicial Review (PK)" to "Reconsideration of a Final Judgment (PK)".
- New file exports/legal_sources.csv: the source registry with status, replacement and links. UU 8/1981 stays listed as REPEALED.
- taxonomy.csv: two new columns at the end, legal_provision_references and valid_from.
- taxonomy.ttl and taxonomy.jsonld: status, review status, notes and article references are now included; scope notes are marked as English.
- New file reports/changes-1.0.0-to-1.1.0.csv: every changed field with old and new value.

### To decide in the human review

1. 000017: no article that states the presumption of innocence in general terms was found in the parts of UU 20/2025 that were read (not read: about Pasal 125 to 150 and Pasal 352 to 369); UU 48/2009 Pasal 8 ayat (1) is used as the main basis.
2. 000026: the wider meaning of a witness comes from criminal procedure. Should civil cases get a separate concept?
3. 000040: the law does not define Pengamatan Hakim; the definition here is a proposal.
4. 000006, 000007 and 000008 (tax, commercial, competition law) still cite only general laws and need their own statutes.
5. Cases that started before 2 January 2026 can fall under transitional rules (UU 20/2025 Pasal 361); these are not modelled.
6. Constitutional Court: petitions 111/PUU-XXIV/2026 (Pasal 235 ayat (1) huruf e, barang bukti) and 118/PUU-XXIV/2026 (huruf g, pengamatan hakim) were both inadmissible on 12 May 2026, without a decision on the merits. Other petitions were not searched.
7. 000010: UU 1/2026 amended the KUHP; the effect on Chapter XXXV was not checked article by article.

### Not changed

reports/implementation-report.md, reports/repository-audit.md and reports/legacy-mapping-report.md describe the build of version 1.0.0.

### Repository only (not on Kaggle)

- Seeds, source registry and relationships updated; the exports are rebuilt from them and match the Kaggle files.
- Exporter: new CSV columns, fuller JSON-LD and Turtle, and `legal_sources.csv`. The version comes from `src/__init__.py`.
- New fields `legal_status`, `replaced_by` and `short_title` for legal sources; two new verification statuses in the JSON Schemas.
- New validation warning `REPEALED_LEGAL_SOURCE`.
- Tests updated from 38 to 43 concepts, and new tests added.
- An existing local SQLite file must be rebuilt with `scripts/initialise_taxonomy.py`.

## [1.0.0] - 2026-12-11

### Added
- Repository audit report (`reports/repository-audit.md`) and proposed compatibility layer (`governance/compatibility-layer.md`) for missing upstream modules `00`–`03`.
- Governance framework (`governance/`) covering charter, concept creation, review policy, legal source provenance, temporal versioning, and human approval workflow.
- Five JSON Schemas (`schemas/`) for concepts, concept schemes, relationships, legal references, and legacy mappings.
- Ten independent SKOS-inspired concept schemes (`schemes/`) and nine domain-specific extension modules (`domains/`).
- Source-grounded initial Indonesian legal taxonomy MVP (`data/concepts/`, `data/relationships/`, `data/legal-references/`) and clearly labelled synthetic examples (`data/synthetic-examples/`).
- Non-destructive legacy mapping layer (`mappings/`) with default `--dry-run` import mode.
- Operational SQLite database (`database/taxonomy.sqlite`) with 19 normalized tables, foreign keys, indexes, and audit logging.
- Python taxonomy engine (`src/`), CLI scripts (`scripts/`), and local Streamlit review console (`dashboard/app.py` bound to `127.0.0.1`).
- Offline automated test suite (`tests/`) with 40+ tests covering concept lifecycle, hierarchy, provenance, temporal validity, mappings, exports, and end-to-end validation.
