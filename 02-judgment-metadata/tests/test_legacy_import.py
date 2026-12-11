"""Tests for legacy workbook inspection, sheet inventory, mapping validation, rejected mapping, and import."""

import openpyxl
import pytest

from importers.excel_importer import import_excel_sheet
from importers.import_mapping import FieldMappingRule, validate_import_mapping
from importers.legacy_workbook_inspector import inspect_workbook


def _create_sample_workbook(path):
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Master_Putusan"
    ws1.append(["nomor_perkara", "pengadilan", "tanggal_putusan", "catatan_internal", "empty_col"])
    ws1.append(["10/Pdt.G/2024/PN Jkt.Pst", "PN Jakarta Pusat", "15 Agustus 2024", "internal note", None])
    ws1.append(["10/Pdt.G/2024/PN Jkt.Pst", "PN Jakarta Pusat", "20 Agustus 2024", "dup id", None])

    ws2 = wb.create_sheet("Ref_Courts")
    ws2.append(["court_code", "court_name"])
    ws2.append(["PN-JKT-PST", "Pengadilan Negeri Jakarta Pusat"])
    wb.save(path)
    wb.close()


def test_legacy_workbook_inspection_and_sheet_inventory(tmp_path):
    wb_path = tmp_path / "legacy_sample.xlsx"
    _create_sample_workbook(wb_path)
    original_bytes = wb_path.read_bytes()

    report = inspect_workbook(wb_path)
    assert report.workbook_filename == "legacy_sample.xlsx"
    assert report.sheet_count == 2
    assert [s.sheet_name for s in report.sheets] == ["Master_Putusan", "Ref_Courts"]
    assert report.sheets[0].row_count == 2
    assert report.sheets[0].column_count == 5
    assert "empty_col" in report.sheets[0].empty_columns
    assert report.sheets[0].duplicate_identifier_candidates == 1
    # Verify original workbook was not modified
    assert wb_path.read_bytes() == original_bytes


def test_legacy_mapping_validation_and_rejected_mapping(tmp_path):
    # Ambiguous merge should fail validation
    bad_rules = [
        FieldMappingRule("nomor_perkara", "case_information.case_number_original", "DIRECT"),
        FieldMappingRule("no_perkara", "case_information.case_number_original", "DIRECT"),
    ]
    bad_res = validate_import_mapping(bad_rules)
    assert not bad_res.is_valid

    # Valid rules with rejected column
    good_rules = [
        FieldMappingRule("nomor_perkara", "case_information.case_number_original", "DETERMINISTIC_NORM"),
        FieldMappingRule("pengadilan", "court_information.court_name_original", "DETERMINISTIC_NORM"),
        FieldMappingRule("tanggal_putusan", "decision_information.judgment_date_original", "DETERMINISTIC_NORM"),
        FieldMappingRule("catatan_internal", "REJECTED", "REJECTED"),
    ]
    good_res = validate_import_mapping(good_rules)
    assert good_res.is_valid
    assert "catatan_internal" in good_res.rejected_columns

    wb_path = tmp_path / "legacy_sample.xlsx"
    _create_sample_workbook(wb_path)
    records, manifest = import_excel_sheet(wb_path, "Master_Putusan", good_rules, "LEGACY_WORKBOOK")
    assert manifest.imported_record_count == 2
    assert records[0]["case_information"]["case_number_normalised"] == "10/Pdt.G/2024/PN Jkt.Pst"
    assert records[0]["decision_information"]["judgment_date"] == "2024-08-15"
