"""Reproducible data preparation pipeline for the ExecView BI project.

Reads the untouched raw AdventureWorks Sales Excel workbook, applies safe,
documented cleaning and type standardization without dropping valid records or
sentinel keys (-1), exports cleaned CSV tables and an independent monthly
targets table to data/processed/, and writes a transformation manifest.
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


def prepare_targets(
    sales_df: pd.DataFrame,
    territory_df: pd.DataFrame,
    date_df: pd.DataFrame,
) -> tuple[pd.DataFrame, list[str]]:
    """Build monthly regional targets from prior-year actuals with a 10% uplift."""
    required_columns = {
        "Sales_data": (sales_df, {"SalesTerritoryKey", "OrderDateKey", "Sales Amount"}),
        "Sales Territory_data": (territory_df, {"SalesTerritoryKey", "Region"}),
        "Date_data": (date_df, {"DateKey", "Date", "Fiscal Year", "Fiscal Quarter"}),
    }
    for table_name, (frame, required) in required_columns.items():
        missing = required.difference(frame.columns)
        if missing:
            raise ValueError(f"{table_name} is missing required target-generation columns: {sorted(missing)}")

    calendar = date_df[["DateKey", "Date", "Fiscal Year", "Fiscal Quarter"]].copy()
    calendar["date_key"] = pd.to_numeric(calendar["DateKey"], errors="raise").astype("int64")
    calendar["date"] = pd.to_datetime(calendar["Date"], errors="raise").dt.normalize()
    calendar["month_start"] = calendar["date"].dt.to_period("M").dt.to_timestamp()
    if calendar["date_key"].duplicated().any():
        raise ValueError("Date_data contains duplicate DateKey values.")

    sales = sales_df[["SalesTerritoryKey", "OrderDateKey", "Sales Amount"]].copy()
    sales = sales.rename(
        columns={
            "SalesTerritoryKey": "sales_territory_key",
            "OrderDateKey": "order_date_key",
            "Sales Amount": "sales_amount",
        }
    )
    sales["sales_territory_key"] = pd.to_numeric(sales["sales_territory_key"], errors="raise").astype("int64")
    sales["order_date_key"] = pd.to_numeric(sales["order_date_key"], errors="raise").astype("int64")
    sales["sales_amount"] = pd.to_numeric(sales["sales_amount"], errors="raise")
    sales = sales.merge(
        calendar[["date_key", "date", "month_start"]],
        left_on="order_date_key",
        right_on="date_key",
        how="left",
        validate="many_to_one",
    )
    if sales["date"].isna().any():
        raise ValueError(f"{int(sales['date'].isna().sum())} sales rows have no matching Date_data row.")

    territories = territory_df[["SalesTerritoryKey", "Region"]].copy()
    territories = territories.rename(
        columns={"SalesTerritoryKey": "sales_territory_key", "Region": "region"}
    )
    territories["sales_territory_key"] = pd.to_numeric(
        territories["sales_territory_key"], errors="raise"
    ).astype("int64")
    if territories["sales_territory_key"].duplicated().any():
        raise ValueError("Sales Territory_data contains duplicate SalesTerritoryKey values.")
    sales = sales.merge(
        territories,
        on="sales_territory_key",
        how="left",
        validate="many_to_one",
    )
    if sales["region"].isna().any():
        raise ValueError(f"{int(sales['region'].isna().sum())} sales rows have no matching territory.")

    actuals = (
        sales.groupby(["sales_territory_key", "month_start"], as_index=False)["sales_amount"]
        .sum()
    )
    first_month = sales["month_start"].min()
    last_month = sales["month_start"].max()
    months = calendar.loc[
        calendar["date"].eq(calendar["month_start"]),
        ["date_key", "month_start", "Fiscal Year", "Fiscal Quarter"],
    ].drop_duplicates("date_key")
    months = months.loc[months["month_start"].between(first_month, last_month)].copy()
    months = months.rename(
        columns={"Fiscal Year": "fiscal_year", "Fiscal Quarter": "fiscal_quarter"}
    )
    months["fiscal_month"] = ((months["month_start"].dt.month - 7) % 12 + 1).astype("int64")
    if months.empty:
        raise ValueError("No month-start dates were found for the sales date range.")

    active_territories = territories.loc[
        territories["sales_territory_key"].isin(actuals["sales_territory_key"].unique())
    ].copy()
    grid = active_territories.assign(_cross_key=1).merge(
        months.assign(_cross_key=1), on="_cross_key"
    ).drop(columns="_cross_key")
    grid = grid.merge(
        actuals,
        on=["sales_territory_key", "month_start"],
        how="left",
        validate="one_to_one",
    )
    grid = grid.rename(columns={"sales_amount": "actual_sales"})
    grid["actual_sales"] = grid["actual_sales"].fillna(0.0)

    fiscal_year_number = pd.to_numeric(
        grid["fiscal_year"].str.extract(r"(\d{4})", expand=False),
        errors="raise",
    ).astype("int64")
    baseline = grid["fiscal_year"].eq("FY2018")
    grid["target_basis_fiscal_year"] = "FY" + (fiscal_year_number - 1).astype(str)
    grid.loc[baseline, "target_basis_fiscal_year"] = "FY2018"
    grid["target_basis_month_start"] = grid["month_start"]
    grid.loc[~baseline, "target_basis_month_start"] = (
        grid.loc[~baseline, "target_basis_month_start"] - pd.DateOffset(years=1)
    )
    basis_actuals = actuals.rename(
        columns={
            "month_start": "target_basis_month_start",
            "sales_amount": "target_basis_sales",
        }
    )
    yearly_average = (
        grid.groupby(["sales_territory_key", "fiscal_year"], as_index=False)["actual_sales"]
        .mean()
        .rename(
            columns={
                "fiscal_year": "target_basis_fiscal_year",
                "actual_sales": "fallback_basis_sales",
            }
        )
    )
    grid = grid.merge(
        basis_actuals,
        on=["sales_territory_key", "target_basis_month_start"],
        how="left",
        validate="many_to_one",
    )
    grid = grid.merge(
        yearly_average,
        on=["sales_territory_key", "target_basis_fiscal_year"],
        how="left",
        validate="many_to_one",
    )
    grid.loc[baseline, "target_basis_sales"] = grid.loc[baseline, "actual_sales"]
    fallback = grid["target_basis_sales"].isna() | grid["target_basis_sales"].le(0)
    grid["target_basis_method"] = "same-month actual"
    grid.loc[fallback, "target_basis_sales"] = grid.loc[fallback, "fallback_basis_sales"]
    grid.loc[fallback, "target_basis_method"] = "region fiscal-year average fallback"
    invalid_basis = grid["target_basis_sales"].isna() | grid["target_basis_sales"].le(0)
    if invalid_basis.any():
        sample = grid.loc[
            invalid_basis, ["region", "fiscal_year", "fiscal_month"]
        ].head(5).to_dict("records")
        raise ValueError(
            f"Cannot create positive targets for {int(invalid_basis.sum())} region-months; "
            f"missing or zero basis sales. Examples: {sample}"
        )

    grid["target_sales"] = grid["target_basis_sales"] * 1.10
    result = grid[
        [
            "sales_territory_key",
            "region",
            "date_key",
            "fiscal_year",
            "fiscal_quarter",
            "fiscal_month",
            "actual_sales",
            "target_basis_fiscal_year",
            "target_basis_method",
            "target_basis_sales",
            "target_sales",
        ]
    ].sort_values(["sales_territory_key", "date_key"], ignore_index=True)

    notes = [
        "Joined Sales_data.OrderDateKey to Date_data.DateKey and aggregated sales by territory and month.",
        "Used the first day of each month as date_key for the Dim_Date relationship; fiscal_month is July=1 through June=12.",
        "Set FY2018 targets to the same FY2018 month actual as a non-zero baseline; FY2019 and FY2020 use prior-fiscal-year same-month actuals.",
        "When same-month basis sales are absent or zero, used that territory's average monthly sales in the basis fiscal year and recorded the fallback method.",
        "Calculated target_sales as target_basis_sales multiplied by 1.10; excluded territories without sales facts.",
    ]
    return result, notes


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
        "derived_tables": [],
    }
    raw_tables: dict[str, pd.DataFrame] = {}

    for sheet in excel_file.sheet_names:
        raw_df = pd.read_excel(excel_file, sheet_name=sheet)
        raw_tables[sheet] = raw_df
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

    target_sheet_names = {
        to_snake_case(sheet)
        for sheet in excel_file.sheet_names
        if to_snake_case(sheet) in {"targets", "sales_targets"}
    }
    if target_sheet_names:
        logger.info(
            "Source target sheet(s) found and exported as cleaned tables: %s",
            ", ".join(sorted(target_sheet_names)),
        )
    else:
        required_sheets = {"Sales_data", "Sales Territory_data", "Date_data"}
        missing_sheets = required_sheets.difference(raw_tables)
        if missing_sheets:
            raise ValueError(
                "Cannot generate fact_targets.csv; workbook is missing required sheets: "
                f"{sorted(missing_sheets)}"
            )

        targets, target_notes = prepare_targets(
            raw_tables["Sales_data"],
            raw_tables["Sales Territory_data"],
            raw_tables["Date_data"],
        )
        target_path = processed_dir / "fact_targets.csv"
        targets.to_csv(target_path, index=False)
        logger.info(
            "Generated regional monthly targets (%d rows, %d cols) -> %s",
            *targets.shape,
            target_path,
        )
        manifest["derived_tables"].append(
            {
                "table": "fact_targets",
                "output_file": str(target_path),
                "rows": int(targets.shape[0]),
                "columns": list(targets.columns),
                "transformations": target_notes,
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
