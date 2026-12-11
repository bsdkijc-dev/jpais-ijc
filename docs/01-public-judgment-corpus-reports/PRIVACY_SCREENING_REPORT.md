# Privacy Screening Report

**Status:** `PASS` (`S0_SYNTHETIC` demonstration; real-world corpus `NOT TESTED` due to 0 real PDFs)

## Screening Results
- **Privacy Screening Coverage:** 3 / 3 (100.0%) of registered synthetic documents.
- **Flagged & Quarantined:** 1 (`syn_putusan_02_pii.pdf` — detected `NATIONAL_ID_NIK` and `CHILD_OR_MINOR_INFO`, risk level `CRITICAL`, quarantined and marked `RESTRICTED_NO_EXPORT`).
- **Human Review Gate:** Enforced (`test_privacy_gates.py` confirms unscreened documents cannot pass `release_gate.py`).
- **Restricted Export Exclusion:** Verified (`EXP-F1F36B1032AF` excluded the restricted document).
