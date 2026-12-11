# NORMALISATION STANDARD

Implemented deterministically in `normalisation/`:

1. **Case Numbers (`normalise_case_numbers.py`)**:
   - Preserve `case_number_original` unchanged.
   - Normalise whitespace and slash spacing; preserve prefixes (`K`, `PK`) and court suffixes.
   - Never collapse distinct case numbers merely because numeric components match.
2. **Dates (`normalise_dates.py`)**:
   - Preserve `judgment_date_original`.
   - Convert verified Indonesian (`DD Bulan YYYY`) and ISO dates to `YYYY-MM-DD`.
   - Flag ambiguous numeric dates (e.g., `05/06/2024`); never guess missing day, month, or year.
3. **Court Names (`normalise_court_names.py`)**:
   - Map only against verified entries in `dictionaries/courts.csv`.
   - Maintain historical courts (`is_historical = true`, e.g., `Landraad Batavia`, `Majelis Pertimbangan Pajak`) separately.
   - Unmatched courts remain `UNMAPPED`.
4. **Case Types (`normalise_case_types.py`)**:
   - Map only against `dictionaries/case_types.csv`; unknown categories remain `"UNMAPPED"`.
