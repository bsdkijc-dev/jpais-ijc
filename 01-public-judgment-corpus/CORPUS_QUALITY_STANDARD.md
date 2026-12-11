# Corpus Quality Standard

Quality reporting (`services/quality_service.py`) strictly separates the following distinct stages and never presents them as equivalent:
1. `total_registered`
2. `technically_valid`
3. `metadata_verified`
4. `privacy_reviewed`
5. `human_reviewed`
6. `eligible_for_next_stage`
7. `approved_for_publication`

Technical PDF inspection (`processing/pdf_inspector.py`) classifies documents as `TEXT_PDF`, `SCANNED_PDF`, `MIXED_PDF`, `IMAGE_ONLY`, or `UNKNOWN`, without modifying original files.
