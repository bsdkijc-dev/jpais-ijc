# LEGACY WORKBOOK ASSESSMENT

- **Workbook Filename**: `JPAIS_Master_Judicial_Open_Data_2025.xlsx`
- **Source SHA-256**: `3ec5553824ba8292423d199ab82eafba00f6da81cba6732f1d425b45ca3ee4b1`
- **Inspected At**: `2026-12-11T03:43:16.098139+00:00`
- **Sheet Count**: 3

## Sheet: `Master_20_Indicators`
- Rows: 20 | Columns: 11 | Duplicate ID Candidates: 0
- Empty Columns: None
- Potential Conflicts: Column 'value' has mixed data types: MIXED(float,int)

| Column | Type | Null % | Distinct | ID Candidate | Relationship Candidate |
|---|---|---:|---:|---|---|
| `dataset_id` | `str` | 0.0% | 20 | True | True |
| `category` | `str` | 0.0% | 5 | False | False |
| `code` | `str` | 0.0% | 20 | False | False |
| `name_id` | `str` | 0.0% | 20 | True | True |
| `name_en` | `str` | 0.0% | 20 | False | False |
| `value` | `MIXED(float,int)` | 0.0% | 19 | False | False |
| `unit` | `str` | 0.0% | 12 | False | False |
| `page` | `int` | 0.0% | 17 | False | False |
| `reporting_year` | `int` | 0.0% | 1 | False | False |
| `institution` | `str` | 0.0% | 1 | False | False |
| `source_document` | `str` | 0.0% | 1 | False | False |

## Sheet: `Longitudinal_2021_2025`
- Rows: 5 | Columns: 11 | Duplicate ID Candidates: 0
- Empty Columns: None
- Potential Conflicts: None

| Column | Type | Null % | Distinct | ID Candidate | Relationship Candidate |
|---|---|---:|---:|---|---|
| `reporting_year` | `int` | 0.0% | 5 | False | False |
| `carryover_previous_year` | `int` | 0.0% | 4 | False | False |
| `incoming_cases` | `int` | 0.0% | 5 | False | False |
| `total_caseload` | `int` | 0.0% | 5 | False | False |
| `disposed_cases` | `int` | 0.0% | 5 | False | False |
| `remaining_backlog` | `int` | 0.0% | 4 | False | False |
| `clearance_rate_pct` | `float` | 0.0% | 5 | False | False |
| `institution` | `str` | 0.0% | 1 | False | False |
| `source_document` | `str` | 0.0% | 1 | False | False |
| `source_page` | `int` | 0.0% | 1 | False | False |
| `source_table` | `str` | 0.0% | 1 | False | False |

## Sheet: `Data_Dictionary`
- Rows: 12 | Columns: 3 | Duplicate ID Candidates: 0
- Empty Columns: None
- Potential Conflicts: None

| Column | Type | Null % | Distinct | ID Candidate | Relationship Candidate |
|---|---|---:|---:|---|---|
| `field_name` | `str` | 0.0% | 12 | False | False |
| `data_type` | `str` | 0.0% | 3 | False | False |
| `description` | `str` | 0.0% | 12 | False | False |
