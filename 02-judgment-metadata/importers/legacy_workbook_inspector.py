"""Non-destructive legacy Excel workbook inspector for JPAIS-IJC."""

import argparse
import datetime as dt
import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List

import openpyxl


@dataclass
class ColumnInspection:
    name: str
    inferred_dtype: str
    null_count: int
    null_percentage: float
    distinct_count: int
    is_identifier_candidate: bool
    is_relationship_candidate: bool


@dataclass
class SheetInspection:
    sheet_name: str
    row_count: int
    column_count: int
    empty_columns: List[str]
    duplicate_identifier_candidates: int
    columns: List[ColumnInspection]
    potential_schema_conflicts: List[str] = field(default_factory=list)


@dataclass
class WorkbookInspectionReport:
    workbook_filename: str
    workbook_path: str
    source_hash: str
    inspected_at: str
    sheet_count: int
    sheets: List[SheetInspection]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _infer_dtype(values: List[Any]) -> str:
    non_null = [v for v in values if v is not None and str(v).strip() != ""]
    if not non_null:
        return "EMPTY"
    types = set(type(v).__name__ for v in non_null)
    if len(types) == 1:
        return next(iter(types))
    return "MIXED(" + ",".join(sorted(types)) + ")"


def inspect_workbook(workbook_path: str | Path) -> WorkbookInspectionReport:
    """
    Read-only inspection of an Excel workbook.
    Never modifies or overwrites the original workbook.
    """
    path = Path(workbook_path)
    if not path.exists():
        raise FileNotFoundError(f"Workbook not found: {path}")

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheets_report: List[SheetInspection] = []

    try:
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            rows_iter = ws.iter_rows(values_only=True)
            header_row = next(rows_iter, None)
            if header_row is None:
                sheets_report.append(
                    SheetInspection(
                        sheet_name=sheet_name,
                        row_count=0,
                        column_count=0,
                        empty_columns=[],
                        duplicate_identifier_candidates=0,
                        columns=[],
                        potential_schema_conflicts=["Empty sheet with no header row"],
                    )
                )
                continue

            col_names = [
                str(c).strip() if c is not None and str(c).strip() != "" else f"UNNAMED_COL_{idx}"
                for idx, c in enumerate(header_row)
            ]
            data_rows = list(rows_iter)
            row_count = len(data_rows)
            col_count = len(col_names)

            col_inspections: List[ColumnInspection] = []
            empty_cols: List[str] = []
            conflicts: List[str] = []
            dup_id_count = 0

            seen_lower_names: Dict[str, str] = {}
            for cname in col_names:
                low = cname.lower()
                if low in seen_lower_names:
                    conflicts.append(f"Duplicate/case-colliding column name: '{cname}' vs '{seen_lower_names[low]}'")
                else:
                    seen_lower_names[low] = cname

            for cidx, cname in enumerate(col_names):
                vals = [r[cidx] if cidx < len(r) else None for r in data_rows]
                null_cnt = sum(1 for v in vals if v is None or str(v).strip() == "")
                null_pct = round((null_cnt / row_count) * 100.0, 2) if row_count > 0 else 100.0
                non_null = [str(v).strip() for v in vals if v is not None and str(v).strip() != ""]
                distinct_cnt = len(set(non_null))

                if null_cnt == row_count and row_count > 0:
                    empty_cols.append(cname)

                low = cname.lower()
                is_id = any(tok in low for tok in ("id", "nomor", "no_perkara", "kode", "uuid"))
                is_rel = any(tok in low for tok in ("ref", "parent", "related", "fk_", "_id", "pengadilan"))

                if is_id and non_null:
                    dups = len(non_null) - distinct_cnt
                    if dups > 0:
                        dup_id_count += dups

                dtype = _infer_dtype(vals)
                if dtype.startswith("MIXED("):
                    conflicts.append(f"Column '{cname}' has mixed data types: {dtype}")

                col_inspections.append(
                    ColumnInspection(
                        name=cname,
                        inferred_dtype=dtype,
                        null_count=null_cnt,
                        null_percentage=null_pct,
                        distinct_count=distinct_cnt,
                        is_identifier_candidate=is_id,
                        is_relationship_candidate=is_rel,
                    )
                )

            sheets_report.append(
                SheetInspection(
                    sheet_name=sheet_name,
                    row_count=row_count,
                    column_count=col_count,
                    empty_columns=empty_cols,
                    duplicate_identifier_candidates=dup_id_count,
                    columns=col_inspections,
                    potential_schema_conflicts=conflicts,
                )
            )
    finally:
        wb.close()

    return WorkbookInspectionReport(
        workbook_filename=path.name,
        workbook_path=str(path),
        source_hash=_sha256(path),
        inspected_at=dt.datetime.now(dt.timezone.utc).isoformat(),
        sheet_count=len(sheets_report),
        sheets=sheets_report,
    )


def render_assessment_markdown(report: WorkbookInspectionReport) -> str:
    lines = [
        "# LEGACY WORKBOOK ASSESSMENT",
        "",
        f"- **Workbook Filename**: `{report.workbook_filename}`",
        f"- **Source SHA-256**: `{report.source_hash}`",
        f"- **Inspected At**: `{report.inspected_at}`",
        f"- **Sheet Count**: {report.sheet_count}",
        "",
    ]
    for s in report.sheets:
        lines.extend([
            f"## Sheet: `{s.sheet_name}`",
            f"- Rows: {s.row_count} | Columns: {s.column_count} | Duplicate ID Candidates: {s.duplicate_identifier_candidates}",
            f"- Empty Columns: {', '.join(s.empty_columns) if s.empty_columns else 'None'}",
            f"- Potential Conflicts: {', '.join(s.potential_schema_conflicts) if s.potential_schema_conflicts else 'None'}",
            "",
            "| Column | Type | Null % | Distinct | ID Candidate | Relationship Candidate |",
            "|---|---|---:|---:|---|---|",
        ])
        for c in s.columns:
            lines.append(
                f"| `{c.name}` | `{c.inferred_dtype}` | {c.null_percentage}% | {c.distinct_count} | {c.is_identifier_candidate} | {c.is_relationship_candidate} |"
            )
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only JPAIS legacy Excel workbook inspector")
    parser.add_argument("workbook", help="Path to the legacy .xlsx workbook")
    parser.add_argument("--out", default="reports/LEGACY_WORKBOOK_ASSESSMENT.md", help="Output markdown report path")
    args = parser.parse_args()

    report = inspect_workbook(args.workbook)
    md = render_assessment_markdown(report)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(md, encoding="utf-8")
    print(f"Wrote {out_path} ({report.sheet_count} sheets, sha256={report.source_hash})")


if __name__ == "__main__":
    main()
