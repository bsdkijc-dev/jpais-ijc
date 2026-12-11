# Inter-Annotator Agreement Standard (`INTER_ANNOTATOR_AGREEMENT_STANDARD.md`)

## Supported Metrics
- **Percentage Agreement:** Baseline raw agreement across dual-annotated items.
- **Cohen's Kappa ($\kappa$):** Used for **two independent annotators** classifying mutually exclusive single-label items.
- **Fleiss' Kappa ($\kappa_F$):** Used for **three or more independent annotators** classifying mutually exclusive single-label items.
- **Confusion Matrix & Category-Specific Disagreement:** Identifies systematic boundary confusion (e.g., `PARTY_ALLEGATION` vs. `COURT_FINDING`).

## Statistical Assumptions & Safeguards
1. **Independence Requirement:** `reviewer_agreement.py` explicitly separates **independent dual annotation** (`mode="INDEPENDENT_ANNOTATION"`) from **AI-verification review** (`mode="AI_VERIFICATION_CHECK"`). Checking an AI label is not treated as independent agreement.
2. **Minimum Sample Guard:** When sample size is `< 5` or category variance is zero (degenerate marginal distribution), kappa is reported as `None` with an explicit note rather than computed mechanically.
