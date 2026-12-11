# Approval Workflow

**Status:** PROPOSED  
**Version:** 1.0.0

## Lifecycle States

```text
DRAFT -> PROPOSED -> UNDER_REVIEW -> APPROVED -> ACTIVE -> SUPERSEDED / DEPRECATED / WITHDRAWN
```

## Transition Rules
1. `DRAFT -> PROPOSED`: Permitted by automated engine or taxonomy engineer once required schema fields are populated.
2. `PROPOSED -> UNDER_REVIEW`: Triggered when queued for human legal expert review.
3. `UNDER_REVIEW -> APPROVED`: **Blocking Gate:** Requires human reviewer sign-off + passing `taxonomy_validation` (zero blocking errors, verified provenance).
4. `APPROVED -> ACTIVE`: Operational release into controlled vocabulary exports.
5. `ACTIVE -> SUPERSEDED | DEPRECATED | WITHDRAWN`: Non-destructive retirement with `successor_concept` or deprecation rationale recorded in `concept_versions` and `taxonomy_audit_logs`.
