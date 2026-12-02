# Temporal Legal Data Policy

## 1. Core Temporal Rules
1. Legal instruments (`LegalInstrument`) and provisions (`LegalProvision`) must record `effective_from` and, where repealed or superseded, `effective_until`.
2. Amendments (`AMENDS`), repeals (`REPEALS`), replacements (`REPLACES`), and supersessions (`SUPERSEDES`) must reference official legal sources.
3. Point-in-time queries for a judgment must filter provisions by `effective_from <= decision_date` and (`effective_until IS NULL` OR `effective_until >= decision_date`).
4. Current law must never be retroactively assumed to have governed an earlier judicial decision.
