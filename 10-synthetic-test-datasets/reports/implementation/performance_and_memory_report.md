# Performance & Memory Safeguards Report

**Generated (UTC):** 2026-12-02T06:07:55.681759+00:00

- Chunk size: `500` records per flush.
- Disk headroom check: `>= 5x` estimated output size before write.
- Target RSS ceiling: `< 250 MB` for `large` (`10,000`) and `stress` profiles.
