"""Reusable Excel workbook data audit script for the ExecView BI project.

Inspects all sheets in an Excel workbook, computes table-level and column-level
statistics, detects data quality issues and candidate keys/relationships, and
exports structured CSV and JSON audit reports.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)

PLACEHOLDER_VALUES = {"na", "n/a", "none", "null", "nan", "-", "--", "unknown", ""}


def detect_semantic_type(series: pd.Series) -> str:
    """Infer a high-level semantic type for a pandas Series."""
    if pd.api.types.is_bool_dtype(series):
        return "boolean"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    if pd.api.types.is_integer_dtype(series):
        return "integer"
    if pd.api.types.is_float_dtype(series):
        return "float"
    if pd.api.types.is_string_dtype(series) or series.dtype == object:
        non_null = series.dropna()
        if non_null.empty:
            return "empty"
        sample = non_null.astype(str).head(200)
        parsed_dates = pd.to_datetime(sample, errors="coerce", format="mixed")
        if parsed_dates.notna().mean() >= 0.8:
            return "date_string"
        return "text"
    return str(series.dtype)


def inspect_column(df: pd.DataFrame, col: str) -> dict[str, Any]:
    """Compute detailed quality metrics for a single DataFrame column."""
    series = df[col]
    total_rows = len(df)
    null_count = int(series.isna().sum())
    null_pct = round((null_count / total_rows) * 100, 2) if total_rows > 0 else 0.0
    non_null = series.dropna()
    unique_count = int(non_null.nunique())
    unique_pct = round((unique_count / len(non_null)) * 100, 2) if len(non_null) > 0 else 0.0
    semantic_type = detect_semantic_type(series)

    col_info: dict[str, Any] = {
        "column_name": str(col),
        "pandas_dtype": str(series.dtype),
        "semantic_type": semantic_type,
        "non_null_count": int(len(non_null)),
        "null_count": null_count,
        "null_pct": null_pct,
        "unique_count": unique_count,
        "unique_pct_of_non_null": unique_pct,
        "is_candidate_pk": bool(total_rows > 0 and null_count == 0 and unique_count == total_rows),
        "sample_values": [str(v) for v in non_null.head(3).tolist()],
        "issues": [],
    }

    if null_pct > 0:
        col_info["issues"].append(f"Missing values: {null_count} ({null_pct}%)")

    if pd.api.types.is_numeric_dtype(series) and not pd.api.types.is_bool_dtype(series) and not non_null.empty:
        neg_count = int((non_null < 0).sum())
        zero_count = int((non_null == 0).sum())
        col_info["numeric_stats"] = {
            "min": float(non_null.min()),
            "max": float(non_null.max()),
            "mean": round(float(non_null.mean()), 4),
            "negative_count": neg_count,
            "zero_count": zero_count,
        }
        if neg_count > 0:
            col_info["issues"].append(f"Negative values detected: {neg_count}")

    elif pd.api.types.is_datetime64_any_dtype(series) and not non_null.empty:
        col_info["date_stats"] = {
            "min_date": str(non_null.min()),
            "max_date": str(non_null.max()),
        }

    elif semantic_type in {"text", "date_string"} and not non_null.empty:
        str_vals = non_null.astype(str)
        ws_issues = int((str_vals != str_vals.str.strip()).sum())
        placeholder_count = int(str_vals.str.strip().str.lower().isin(PLACEHOLDER_VALUES).sum())
        col_info["text_stats"] = {
            "leading_trailing_whitespace_count": ws_issues,
            "placeholder_value_count": placeholder_count,
            "min_length": int(str_vals.str.len().min()),
            "max_length": int(str_vals.str.len().max()),
        }
        if ws_issues > 0:
            col_info["issues"].append(f"Leading/trailing whitespace: {ws_issues} rows")
        if placeholder_count > 0:
            col_info["issues"].append(f"Placeholder strings (e.g., NA/None/-): {placeholder_count} rows")
        if semantic_type == "date_string":
            col_info["issues"].append("Stored as string but appears to contain dates")

    return col_info


def audit_sheet(df: pd.DataFrame, sheet_name: str) -> dict[str, Any]:
    """Audit a single Excel worksheet loaded as a DataFrame."""
    row_count, col_count = df.shape
    duplicate_rows = int(df.duplicated().sum())
    duplicate_pct = round((duplicate_rows / row_count) * 100, 2) if row_count > 0 else 0.0

    columns_info = [inspect_column(df, col) for col in df.columns]
    candidate_pks = [c["column_name"] for c in columns_info if c["is_candidate_pk"]]
    date_columns = [
        c["column_name"]
        for c in columns_info
        if c["semantic_type"] in {"datetime", "date_string"}
    ]
    numeric_columns = [
        c["column_name"]
        for c in columns_info
        if c["semantic_type"] in {"integer", "float"}
    ]

    total_cells = row_count * col_count
    total_missing = int(df.isna().sum().sum())
    overall_missing_pct = round((total_missing / total_cells) * 100, 2) if total_cells > 0 else 0.0

    table_issues: list[str] = []
    if duplicate_rows > 0:
        table_issues.append(f"Exact duplicate rows: {duplicate_rows} ({duplicate_pct}%)")
    if total_missing > 0:
        table_issues.append(f"Total missing cells: {total_missing} ({overall_missing_pct}%)")
    if not candidate_pks:
        table_issues.append("No single-column candidate primary key found")

    unnamed_cols = [str(c) for c in df.columns if str(c).startswith("Unnamed:")]
    if unnamed_cols:
        table_issues.append(f"Unnamed columns detected: {unnamed_cols}")

    return {
        "table_name": sheet_name,
        "row_count": int(row_count),
        "column_count": int(col_count),
        "column_names": [str(c) for c in df.columns],
        "total_missing_cells": total_missing,
        "overall_missing_pct": overall_missing_pct,
        "duplicate_rows": duplicate_rows,
        "duplicate_pct": duplicate_pct,
        "candidate_primary_keys": candidate_pks,
        "date_columns": date_columns,
        "numeric_columns": numeric_columns,
        "table_issues": table_issues,
        "columns": columns_info,
    }


def detect_relationships(tables: list[dict[str, Any]], dataframes: dict[str, pd.DataFrame]) -> list[dict[str, Any]]:
    """Identify potential join relationships across tables based on shared column names."""
    col_to_tables: dict[str, list[str]] = {}
    for table in tables:
        tname = table["table_name"]
        for col in table["column_names"]:
            col_to_tables.setdefault(col, []).append(tname)

    relationships: list[dict[str, Any]] = []
    for col, table_list in sorted(col_to_tables.items()):
        if len(table_list) < 2:
            continue
        # Check pairwise value overlap for shared columns
        for i in range(len(table_list)):
            for j in range(i + 1, len(table_list)):
                t1, t2 = table_list[i], table_list[j]
                s1 = set(dataframes[t1][col].dropna().unique())
                s2 = set(dataframes[t2][col].dropna().unique())
                overlap = len(s1 & s2)
                relationships.append(
                    {
                        "column": col,
                        "table_a": t1,
                        "table_a_unique": len(s1),
                        "table_b": t2,
                        "table_b_unique": len(s2),
                        "overlapping_values": overlap,
                    }
                )
    return relationships


def run_audit(input_path: Path, output_dir: Path) -> dict[str, Any]:
    """Execute the full workbook audit and write CSV and JSON reports."""
    if not input_path.exists():
        raise FileNotFoundError(f"Excel workbook not found: {input_path}")

    output_dir.mkdir(parents=True, exist_ok=True)
    logger.info("Loading workbook: %s", input_path)

    excel_file = pd.ExcelFile(input_path, engine="openpyxl")
    sheet_names = excel_file.sheet_names
    logger.info("Discovered %d sheet(s): %s", len(sheet_names), sheet_names)

    dataframes: dict[str, pd.DataFrame] = {}
    table_reports: list[dict[str, Any]] = []

    for sheet in sheet_names:
        logger.info("Auditing sheet: %s", sheet)
        df = pd.read_excel(excel_file, sheet_name=sheet)
        dataframes[sheet] = df
        table_reports.append(audit_sheet(df, sheet))

    relationships = detect_relationships(table_reports, dataframes)

    audit_report = {
        "metadata": {
            "source_file": str(input_path),
            "file_size_bytes": input_path.stat().st_size,
            "audit_timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "sheet_count": len(sheet_names),
        },
        "tables": table_reports,
        "potential_relationships": relationships,
    }

    # Write JSON report
    json_path = output_dir / "audit_report.json"
    with json_path.open("w", encoding="utf-8") as f:
        json.dump(audit_report, f, indent=2, default=str)
    logger.info("Saved JSON audit report: %s", json_path)

    # Write table-level CSV summary
    summary_rows = [
        {
            "table_name": t["table_name"],
            "row_count": t["row_count"],
            "column_count": t["column_count"],
            "total_missing_cells": t["total_missing_cells"],
            "overall_missing_pct": t["overall_missing_pct"],
            "duplicate_rows": t["duplicate_rows"],
            "duplicate_pct": t["duplicate_pct"],
            "candidate_primary_keys": "; ".join(t["candidate_primary_keys"]),
            "date_columns": "; ".join(t["date_columns"]),
            "numeric_columns": "; ".join(t["numeric_columns"]),
            "issues_summary": "; ".join(t["table_issues"]),
        }
        for t in table_reports
    ]
    csv_path = output_dir / "audit_summary.csv"
    pd.DataFrame(summary_rows).to_csv(csv_path, index=False)
    logger.info("Saved CSV audit summary: %s", csv_path)

    # Write column-level CSV detail
    col_rows = []
    for t in table_reports:
        for c in t["columns"]:
            col_rows.append(
                {
                    "table_name": t["table_name"],
                    "column_name": c["column_name"],
                    "pandas_dtype": c["pandas_dtype"],
                    "semantic_type": c["semantic_type"],
                    "non_null_count": c["non_null_count"],
                    "null_count": c["null_count"],
                    "null_pct": c["null_pct"],
                    "unique_count": c["unique_count"],
                    "is_candidate_pk": c["is_candidate_pk"],
                    "issues": "; ".join(c["issues"]),
                }
            )
    col_csv_path = output_dir / "audit_columns.csv"
    pd.DataFrame(col_rows).to_csv(col_csv_path, index=False)
    logger.info("Saved column-level CSV detail: %s", col_csv_path)

    return audit_report


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(description="Audit an Excel workbook for BI readiness.")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/raw/AdventureWorks Sales.xlsx"),
        help="Path to the raw Excel workbook.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("reports"),
        help="Directory where audit CSV and JSON files will be written.",
    )
    return parser.parse_args()


def main() -> int:
    """CLI entry point."""
    args = parse_args()
    try:
        run_audit(args.input, args.output_dir)
        return 0
    except FileNotFoundError as exc:
        logger.error("%s", exc)
        return 1
    except Exception as exc:
        logger.exception("Unexpected error during audit: %s", exc)
        return 2


if __name__ == "__main__":
    sys.exit(main())
