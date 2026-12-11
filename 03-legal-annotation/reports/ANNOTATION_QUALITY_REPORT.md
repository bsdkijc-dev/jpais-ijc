# Annotation Quality Report (`ANNOTATION_QUALITY_REPORT.md`)

**Report Date:** 2026-12-11  
**Quality Run ID:** `QUAL-7480538250` (`SYNTHETIC-JDG-2026-001`, `S0_SYNTHETIC`)

## 1. Six-Dimension Quality Scores (Uncollapsed)

| Quality Dimension | Score | Notes |
|---|---:|---|
| Completeness (`completeness_score`) | `1.0000` | All 7 core annotation types present |
| Source Fidelity (`source_fidelity_score`) | `1.0000` | 18/18 records pass SHA-256 & span verification |
| Classification Consistency (`classification_consistency_score`) | `1.0000` | Zero allegation-vs-finding conflation |
| Provenance Completeness (`provenance_completeness_score`) | `1.0000` | Full `document_id`, `source_text_hash`, `extraction_method` |
| Reviewer Agreement (`reviewer_agreement_score`) | `0.8000` | Cohen's kappa on 6-item independent synthetic benchmark |
| Extraction Reliability (`extraction_reliability_score`) | `1.0000` | 0/18 candidate extractions rejected |

## 2. Confidence Distribution (Synthetic Run)
- `STRONG` (`0.95–1.00`): 1
- `HIGH` (`0.80–0.94`): 13
- `MODERATE` (`0.60–0.79`): 4
- `WEAK` (`0.30–0.59`): 0
- `VERY_WEAK` (`0.00–0.29`): 0
