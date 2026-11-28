# Day 1 Data Audit Report — AdventureWorks Sales

## 1. Dataset Source & Workbook Information

- **Source File:** `AdventureWorks Sales.xlsx` (`data/raw/AdventureWorks Sales.xlsx`)
- **File Size:** `14,322,931` bytes (~13.66 MB / 14.32 MB)
- **Worksheets Discovered:** `7`
- **Audit Script:** [`scripts/data_audit.py`](../scripts/data_audit.py)
- **Machine-Readable Outputs:** [`reports/audit_summary.csv`](../reports/audit_summary.csv), [`reports/audit_columns.csv`](../reports/audit_columns.csv), [`reports/audit_report.json`](../reports/audit_report.json)

## 2. Workbook Table Summary

| Sheet / Table | Rows | Columns | Missing Cells | Missing % | Duplicate Rows | Candidate Primary Key(s) |
|---|---:|---:|---:|---:|---:|---|
| `Sales_data` | 121,253 | 15 | 2,113 | 0.12% | 0 | `SalesOrderLineKey` |
| `Sales Order_data` | 121,253 | 4 | 0 | 0.00% | 0 | `SalesOrderLineKey`, `Sales Order Line` |
| `Customer_data` | 18,485 | 7 | 0 | 0.00% | 0 | `CustomerKey`, `Customer ID` |
| `Date_data` | 1,461 | 7 | 0 | 0.00% | 0 | `DateKey`, `Date`, `Full Date` |
| `Reseller_data` | 702 | 8 | 0 | 0.00% | 0 | `ResellerKey`, `Reseller ID` |
| `Product_data` | 397 | 9 | 56 | 1.57% | 0 | `ProductKey` |
| `Sales Territory_data` | 11 | 4 | 0 | 0.00% | 0 | `SalesTerritoryKey`, `Region` |

## 3. Data Types & Key Structure

- **Integer Keys:** `SalesOrderLineKey`, `ResellerKey`, `CustomerKey`, `ProductKey`, `OrderDateKey`, `DueDateKey`, `SalesTerritoryKey`, `DateKey`, `MonthKey` are `int64`.
- **Float Key Issue:** `ShipDateKey` in `Sales_data` is loaded as `float64` (`20170709.0`) because of `2,113` null values.
- **Datetime vs. Date Strings:** `Date_data.Date` is `datetime64[us]` (`2017-07-01` to `2021-06-30`). `Date_data.Month` (`"2017 Jul"`) and `Date_data.Full Date` (`"2017 Jul, 01"`) are stored as text strings.
- **Monetary & Quantity Columns:** `Order Quantity` is `int64`; `Unit Price`, `Extended Amount`, `Product Standard Cost`, `Total Product Cost`, `Sales Amount`, `Standard Cost`, and `List Price` are `float64`. `Unit Price Discount Pct` is `int64` (all zeros).

## 4. Missing-Value Analysis

Only **2 columns** across the entire 54-column workbook contain missing values:

1. **`Sales_data.ShipDateKey` — 2,113 missing (1.74% of 121,253 rows):**
   - Verified `OrderDateKey` for these rows spans `20200609` to `20200615` (the final 7 days of orders in the dataset), while all orders through `20200608` have populated `ShipDateKey` values.
   - **Interpretation:** Genuine open/unshipped orders as of the dataset snapshot date, **not** corrupt data.
2. **`Product_data.Color` — 56 missing (14.11% of 397 rows):**
   - Concentrated in `Components` (32 rows) and `Accessories` (24 rows) where color is not an applicable product attribute.

## 5. Duplicate Analysis

- **Exact Row Duplicates:** `0` across all 7 worksheets.
- **Natural-Key Multiplicity (Expected Behavior):**
  - `Product_data` has `397` unique `ProductKey` rows but `295` unique `SKU` and `Product` values, reflecting Slowly Changing Dimension (SCD Type 2) historical cost/price versions.
  - `Sales Order_data` has `121,253` unique `SalesOrderLineKey` rows across `31,455` unique `Sales Order` numbers (multiple line items per order).
  - `Customer_data` has `18,485` unique `CustomerKey` rows and `18,401` unique `Customer` names (expected same-name customers).
  - `Reseller_data` has `702` unique `ResellerKey` rows and `700` unique `Reseller` names.

## 6. Data Quality Findings

1. **Sentinel Keys (`-1`) in `Sales_data`, `Customer_data`, and `Reseller_data`:**
   - `Sales_data` contains `ResellerKey = -1` in `60,398` rows and `CustomerKey = -1` in `60,855` rows (`60,398 + 60,855 = 121,253`).
   - Cross-checking against `Sales Order_data.Channel` confirms **100% alignment**: all `60,398` `Internet` rows have `ResellerKey = -1`, and all `60,855` `Reseller` rows have `CustomerKey = -1`.
   - Both `Customer_data` (`CustomerKey = -1`) and `Reseller_data` (`ResellerKey = -1`) include a matching `[Not Applicable]` dimension row so referential integrity is preserved.
2. **`ShipDateKey` Type Coercion:** Nulls force `ShipDateKey` to `float64` in Pandas; must be cast to nullable `Int64` (Python) / `Whole Number` (Power BI).
3. **`Unit Price Discount Pct` Constant Zero:** All `121,253` rows equal `0`. However, `Sales Amount` differs from `Extended Amount` in `3,282` rows, indicating line-level or volume discounts are already reflected in `Sales Amount` (`Extended Amount` = gross, `Sales Amount` = net).
4. **Unused Territory Key:** `Sales Territory_data` contains `11` rows, including `SalesTerritoryKey = 11` (`Corporate HQ`), which has `0` rows in `Sales_data`.
5. **Date Horizon Mismatch:** `Sales_data.OrderDateKey` spans `20170701`–`20200615`, whereas `Date_data` spans `20170701`–`20210630` (includes `FY2021` with no sales).
6. **Whitespace & Placeholders:** `0` leading/trailing whitespace issues and `0` ad-hoc placeholder strings (`NA`, `N/A`, `-`) were found across text columns (apart from the intentional `[Not Applicable]` sentinel rows).

## 7. Cleaning Recommendations

- **Do NOT delete** `-1` sentinel rows or `2,113` null `ShipDateKey` rows — both represent valid business states.
- Cast `ShipDateKey` to nullable integer (`Int64` in Pandas / `Int64.Type` in Power Query).
- Impute `Product_data.Color` nulls with `"Not Applicable"` (or `"No Color"`) for cleaner slicer UX in Power BI.
- Keep `Sales_data` monetary columns as `Fixed Decimal Number` (Currency) in Power BI; hide `Unit Price Discount Pct` if unused in reporting, or document that net revenue is `Sales Amount`.
- Filter or mark `FY2021` in `Date_data` during time-intelligence calculations if comparing completed fiscal years.

## 8. Limitations

- `Sales_data` contains no explicit `Order Status` column; unshipped status is inferred from `ShipDateKey IS NULL` on `2020-06-09` to `2020-06-15`.
- `Customer_data` does not include demographic fields (e.g., age, gender, income) in this workbook extract; customer analytics will focus on geography, RFM/order frequency, and revenue.
- `Product_data` SCD Type 2 history has no `StartDate`/`EndDate` columns in this extract, so `ProductKey` must be used directly as the join key.
