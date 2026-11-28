"""Reproducible data preparation pipeline for the ExecView BI project.

Reads the untouched raw AdventureWorks Sales Excel workbook, applies safe,
documented cleaning and type standardization without dropping valid records or
sentinel keys (-1), exports cleaned CSV tables to data/processed/, and writes
a transformation manifest to reports/preparation_manifest.json.
"""

from __future__ import annotations

import argparse
import json
import logging
import re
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


def to_snake_case(name: str) -> str:
    """Convert a column or table name to clean snake_case."""
    cleaned = re.sub(r"[^0-9a-zA-Z]+", "_", str(name).strip())
    # Insert underscore before camelCase/PascalCase boundaries
    cleaned = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", cleaned)
    return re.sub(r"_+", "_", cleaned).strip("_").lower()


def strip_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Trim leading and trailing whitespace on all string/object columns."""
    df = df.copy()
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)
    return df


def prepare_sales(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Prepare Sales_data fact table."""
    notes: list[str] = []
    df = strip_text_columns(df)

    # Convert ShipDateKey from float64 (caused by 2,113 unshipped nulls) to nullable Int64
    if "ShipDateKey" in df.columns:
        df["ShipDateKey"] = pd.to_numeric(df["ShipDateKey"], errors="coerce").astype("Int64")
        notes.append("Converted ShipDateKey from float64 to nullable Int64; preserved 2,113 NULLs (unshipped orders).")

    notes.append("Preserved ResellerKey=-1 (Internet channel) and CustomerKey=-1 (Reseller channel) sentinel keys.")
    df.columns = [to_snake_case(c) for c in df.columns]
    notes.append("Standardized column names to snake_case.")
    return df, notes


def prepare_product(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Prepare Product_data dimension table."""
    notes: list[str] = []
    df = strip_text_columns(df)

    if "Color" in df.columns:
        missing_color = int(df["Color"].isna().sum())
        df["Color"] = df["Color"].fillna("Not Applicable")
        notes.append(f"Imputed {missing_color} missing Color values (Components/Accessories) with 'Not Applicable'.")

    df.columns = [to_snake_case(c) for c in df.columns]
    notes.append("Standardized column names to snake_case.")
    return df, notes


def prepare_date(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Prepare Date_data dimension table."""
    notes: list[str] = []
    df = strip_text_columns(df)

    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce").dt.strftime("%Y-%m-%d")
        notes.append("Formatted Date column as ISO YYYY-MM-DD.")

    df.columns = [to_snake_case(c) for c in df.columns]
    notes.append("Standardized column names to snake_case.")
    return df, notes


def prepare_generic(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Prepare dimension/order tables that require whitespace trimming and column standardization."""
    df = strip_text_columns(df)
    df.columns = [to_snake_case(c) for c in df.columns]
    return df, ["Trimmed text whitespace and standardized column names to snake_case."]


TABLE_HANDLERS = {
    "Sales_data": prepare_sales,
    "Product_data": prepare_product,
    "Date_data": prepare_date,
}

OUTPUT_FILENAMES = {
    "Sales_data": "fact_sales_clean.csv",
    "Sales Order_data": "dim_sales_order_clean.csv",
    "Sales Territory_data": "dim_sales_territory_clean.csv",
    "Reseller_data": "dim_reseller_clean.csv",
    "Date_data": "dim_date_clean.csv",
    "Product_data": "dim_product_clean.csv",
    "Customer_data": "dim_customer_clean.csv",
}


def run_preparation(input_path: Path, processed_dir: Path, reports_dir: Path) -> dict[str, Any]:
    """Run the reproducible data preparation pipeline."""
    if not input_path.exists():
        raise FileNotFoundError(f"Raw workbook not found: {input_path}")

    processed_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    logger.info("Loading raw workbook (read-only): %s", input_path)
    excel_file = pd.ExcelFile(input_path, engine="openpyxl")

    manifest: dict[str, Any] = {
        "source_file": str(input_path),
        "prepared_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "tables": [],
    }

    for sheet in excel_file.sheet_names:
        raw_df = pd.read_excel(excel_file, sheet_name=sheet)
        handler = TABLE_HANDLERS.get(sheet, prepare_generic)
        clean_df, notes = handler(raw_df)

        out_name = OUTPUT_FILENAMES.get(sheet, f"{to_snake_case(sheet)}_clean.csv")
        out_path = processed_dir / out_name
        clean_df.to_csv(out_path, index=False)
        logger.info("Exported %s (%d rows, %d cols) -> %s", sheet, *clean_df.shape, out_path)

        manifest["tables"].append(
            {
                "source_sheet": sheet,
                "output_file": str(out_path),
                "raw_rows": int(raw_df.shape[0]),
                "raw_cols": int(raw_df.shape[1]),
                "clean_rows": int(clean_df.shape[0]),
                "clean_cols": int(clean_df.shape[1]),
                "rows_removed": int(raw_df.shape[0] - clean_df.shape[0]),
                "transformations": notes,
            }
        )

    manifest_path = reports_dir / "preparation_manifest.json"
    with manifest_path.open("w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    logger.info("Saved preparation manifest: %s", manifest_path)
    return manifest


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(description="Prepare cleaned CSV tables from AdventureWorks Sales.xlsx.")
    parser.add_argument("--input", type=Path, default=Path("data/raw/AdventureWorks Sales.xlsx"))
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--reports-dir", type=Path, default=Path("reports"))
    return parser.parse_args()


def main() -> int:
    """CLI entry point."""
    args = parse_args()
    try:
        run_preparation(args.input, args.processed_dir, args.reports_dir)
        return 0
    except FileNotFoundError as exc:
        logger.error("%s", exc)
        return 1
    except Exception as exc:
        logger.exception("Unexpected error during data preparation: %s", exc)
        return 2


if __name__ == "__main__":
    sys.exit(main())
