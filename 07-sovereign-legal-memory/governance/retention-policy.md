# Memory Retention & Audit Policy

**Module:** `07-sovereign-legal-memory`  
**Status:** Active (v1.0.0)

## 1. Non-Destructive History
Historical legal memory must never be silently deleted. Superseded provisions, corrected annotations, and deprecated taxonomy versions are archived with `memory_version` increments and `updated_at` timestamps.

## 2. Controlled Deletion & Retention
- **Soft-Delete / Tombstone**: Records marked `ARCHIVED` or `REJECTED` remain in the audit log (`memory_audit_log`) with actor, reason, and timestamp.
- **Integrity Checks**: Periodic validation (`scripts/validate_memory.py`) verifies SHA-256 source hashes, detects duplicate memory IDs or content hashes, flags broken document/taxonomy/graph references, and tracks embedding/index rebuild versions.
