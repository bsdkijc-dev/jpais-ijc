# Collection Risk Register

| Risk ID | Description | Likelihood | Impact | Mitigation / Control | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `RISK-001` | Upstream `00-governance-and-standards/` (`GOV-001`) not completed | High | High | Conservative provisional controls; `PENDING_GOVERNANCE_APPROVAL` gating | ACTIVE |
| `RISK-002` | `putusan3.mahkamahagung.go.id` returns `HTTP/2 403` WAF challenge | High | Medium | Automated collection halted (`ACCESS_REVIEW_REQUIRED`); no WAF bypass | MITIGATED |
| `RISK-003` | Unredacted PII (NIK, minors, witnesses) in public court PDFs | Medium | Critical | Mandatory `privacy_risk_scanner.py` + quarantine + human review gate | MITIGATED |
| `RISK-004` | Accidental overwrite or silent alteration of original PDFs | Low | Critical | Immutable `storage/originals/` + SHA-256 verification + `document_versions` | MITIGATED |
| `RISK-005` | Unapproved export of restricted records | Low | Critical | `release_gate.py` + `export_service.py` hard exclusion filters | MITIGATED |
