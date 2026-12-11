# Security and Backup Standard (`GOV-001`)

**Status:** `DRAFT_PENDING_HUMAN_RATIFICATION`

- Local AI services and review consoles bind strictly to `127.0.0.1`.
- Raw originals (`storage/originals/`), quarantine (`storage/quarantine/`), and local SQLite databases (`database/corpus.db`) are excluded from public git commits via `.gitignore`.
- Backups must be taken before any schema migration or bulk operation.
