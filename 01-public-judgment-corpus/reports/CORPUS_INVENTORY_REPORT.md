# Corpus Inventory Report

**Status:** `PASS WITH LIMITATIONS` (`S0_SYNTHETIC` demonstration only; 0 real judicial PDFs in sandbox)

## Baseline Inventory
- **Real Judicial PDFs:** 0 (none present in execution workspace; `00-governance-and-standards/` absent).
- **Synthetic Demonstration Documents (`S0_SYNTHETIC`):** 3 registered in `database/corpus.db` via `local_file_importer.py`:
  - `syn_putusan_01.pdf` (`Perdata`, `PN Sintetis`, `2026-03-10`) — `ELIGIBLE_FOR_METADATA_EXTRACTION`
  - `syn_putusan_02_pii.pdf` (`Pidana`, `PN Sintetis`, `2026-04-12`) — `RESTRICTED_NO_EXPORT` (quarantined)
  - `syn_putusan_03.pdf` (`TUN`, `PTUN Sintetis`, `2026-05-20`) — `ELIGIBLE_FOR_METADATA_EXTRACTION`
- **Controlled Export (`EXP-F1F36B1032AF`):** 2 eligible `S0_SYNTHETIC` records exported; 1 restricted record excluded.
