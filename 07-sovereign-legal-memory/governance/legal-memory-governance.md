# Legal Memory Governance Policy

**Module:** `07-sovereign-legal-memory`  
**Status:** Active (v1.0.0)

## 1. Purpose
This policy governs the creation, storage, retrieval, verification, and maintenance of structured legal memory in JPAIS-IJC. It ensures all legal memory remains sovereign, local-first, source-grounded, auditable, and subordinate to human legal judgment.

## 2. Core Principles
1. **Sovereign & Local-First**: All operational memory, indexes, and retrieval pipelines run locally on approved institutional hardware (e.g., Dell Precision 7540 Ubuntu). External commercial APIs and unapproved cloud uploads are prohibited.
2. **Non-Duplication of Authoritative Records**: Original judgment PDFs and primary statutory texts remain in `01-public-judgment-corpus/`. `07-sovereign-legal-memory/` stores stable identifiers, cryptographic hashes (`SHA-256`), passage pointers, and structured memory records—never full duplicate PDF binaries.
3. **Human Governance**: No AI-generated annotation, classification, or retrieval synthesis may be automatically promoted to `VERIFIED` status. Human reviewer sign-off is mandatory.
4. **Decision-Support Only**: Retrieved outputs and structured contexts assist legal researchers and judicial policy analysts; they do not replace judicial independence or institutional decision-making.
5. **Auditability**: Every retrieval, context assembly, citation validation, and memory mutation is logged with timestamps, query parameters, and verification statuses.
