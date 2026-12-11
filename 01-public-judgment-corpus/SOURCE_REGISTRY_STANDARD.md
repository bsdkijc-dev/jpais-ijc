# Source Registry Standard

Every judicial document source must be registered independently in `source_registry/sources.csv` and `sources` before any document from that source is accepted.

## Controlled Permission Statuses
- `IDENTIFIED`
- `UNDER_ASSESSMENT`
- `ACCESS_REVIEW_REQUIRED`
- `APPROVED_FOR_MANUAL_ACCESS`
- `APPROVED_FOR_AUTOMATED_ACCESS`
- `RESTRICTED`
- `SUSPENDED`
- `REJECTED`

## Mandatory Rules
- An `UNVERIFIED` source must never be assigned `APPROVED_FOR_MANUAL_ACCESS` or `APPROVED_FOR_AUTOMATED_ACCESS`.
- Invalid or unverified URLs are rejected at registration.
- Public accessibility does not imply permission for automated bulk collection.
