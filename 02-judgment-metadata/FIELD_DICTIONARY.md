# FIELD DICTIONARY

Canonical sections defined in `schemas/judgment_metadata.schema.json`:

- **Identity**: `metadata_id`, `judgment_id`, `source_identifier`, `source_document_id`, `canonical_record_id`, `metadata_schema_version`
- **Court Information**: `court_name_original`, `court_name_normalised`, `court_level`, `jurisdiction`, `chamber_or_specialised_court`, `court_location`
- **Case Information**: `case_number_original`, `case_number_normalised`, `case_type_original`, `case_type_normalised`, `case_category`, `procedural_stage`, `related_case_identifier`
- **Decision Information**: `judgment_date` (ISO 8601), `judgment_date_original`, `registration_date`, `decision_type`, `disposition`, `decision_status`, `finality_status`
- **Judicial Composition**: `panel_composition`, `presiding_judge_reference`, `panel_member_references`, `clerk_reference` (subject to privacy safeguards)
- **Document Information**: `document_title`, `document_type`, `language`, `page_count`, `file_format`, `source_document_hash`, `extraction_status`, `OCR_status`
- **Legal Reference Fields**: `legislation_references`, `legal_issue_candidates`, `precedent_references`, `cited_decision_identifiers` (unverified candidates until reviewed)
- **Provenance**: `source_url`, `source_name`, `retrieval_timestamp`, `extraction_method`, `extraction_tool`, `extraction_version`, `source_hash`, `transformation_history`
- **Quality & Verification**: `field_completeness`, `extraction_confidence`, `validation_status`, `human_review_status`, `reviewer_role`, `review_timestamp`, `discrepancy_notes`
- **Classification & Access**: `data_classification`, `privacy_review_status`, `publication_eligibility`, `release_approval_reference`
