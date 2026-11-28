# Power BI Preparation & Day 2 Star-Schema Plan

This document translates Day 1 audit findings into a concrete **Power Query (M)** cleaning checklist and a **Day 2 Star-Schema Modeling Blueprint** for Power BI Desktop.

---

## 1. Recommended Tables for Import & Classification

All 7 worksheets should be imported into Power BI, cleanly renamed into business-friendly model names:

| Source Sheet | Target Model Table | Role | Grain |
|---|---|---|---|
| `Sales_data` | `Fact_Sales` | **Fact** | One row per sales order line item (`121,253` rows) |
| `Sales Order_data` | `Dim_SalesOrder` | **Dimension** *(Degenerate / 1:1)* | One row per sales order line (`121,253` rows) |
| `Date_data` | `Dim_Date` | **Dimension (Calendar)** | One row per day (`1,461` rows) |
| `Product_data` | `Dim_Product` | **Dimension** | One row per `ProductKey` (`397` rows) |
| `Customer_data` | `Dim_Customer` | **Dimension** | One row per `CustomerKey` (`18,485` rows) |
| `Reseller_data` | `Dim_Reseller` | **Dimension** | One row per `ResellerKey` (`702` rows) |
| `Sales Territory_data` | `Dim_SalesTerritory` | **Dimension** | One row per `SalesTerritoryKey` (`11` rows) |

> **Modeling Note on `Sales Order_data`:** Because `Sales Order_data` has a 1-to-1 relationship with `Sales_data` on `SalesOrderLineKey`, it can either be modeled as a 1:1 dimension (`Dim_SalesOrder`, single-direction or bidirectional only if needed) or merged (`Channel`, `Sales Order`) into `Fact_Sales` during Power Query so `Fact_Sales` remains a pure star schema. Keeping `Dim_SalesOrder` or merging `Channel` is a Day 2 design choice.

---

## 2. Recommended Relationships (Using Actual Columns)

| From (Many) | To (One) | Join Column(s) | Cardinality | Status |
|---|---|---|---|---|
| `Fact_Sales[OrderDateKey]` | `Dim_Date[DateKey]` | `OrderDateKey` -> `DateKey` | Many-to-One (`*:1`) | **Active** |
| `Fact_Sales[DueDateKey]` | `Dim_Date[DateKey]` | `DueDateKey` -> `DateKey` | Many-to-One (`*:1`) | **Inactive** (use `USERELATIONSHIP`) |
| `Fact_Sales[ShipDateKey]` | `Dim_Date[DateKey]` | `ShipDateKey` -> `DateKey` | Many-to-One (`*:1`) | **Inactive** (use `USERELATIONSHIP`) |
| `Fact_Sales[ProductKey]` | `Dim_Product[ProductKey]` | `ProductKey` -> `ProductKey` | Many-to-One (`*:1`) | **Active** |
| `Fact_Sales[CustomerKey]` | `Dim_Customer[CustomerKey]` | `CustomerKey` -> `CustomerKey` | Many-to-One (`*:1`) | **Active** |
| `Fact_Sales[ResellerKey]` | `Dim_Reseller[ResellerKey]` | `ResellerKey` -> `ResellerKey` | Many-to-One (`*:1`) | **Active** |
| `Fact_Sales[SalesTerritoryKey]` | `Dim_SalesTerritory[SalesTerritoryKey]` | `SalesTerritoryKey` -> `SalesTerritoryKey` | Many-to-One (`*:1`) | **Active** |
| `Fact_Sales[SalesOrderLineKey]` | `Dim_SalesOrder[SalesOrderLineKey]` | `SalesOrderLineKey` -> `SalesOrderLineKey` | One-to-One (`1:1`) | **Active** |

---

## 3. Recommended Power BI Data Types

- **Surrogate & Foreign Keys** (`*Key` columns, including `ShipDateKey`): `Whole Number` (`Int64.Type`)
- **Calendar Date** (`Dim_Date[Date]`): `Date` (`type date`)
- **Monetary Amounts** (`Unit Price`, `Extended Amount`, `Product Standard Cost`, `Total Product Cost`, `Sales Amount`, `Standard Cost`, `List Price`): `Fixed Decimal Number` (`Currency.Type`)
- **Quantities** (`Order Quantity`): `Whole Number` (`Int64.Type`)
- **Postal Codes & Business IDs** (`Postal Code`, `Customer ID`, `Reseller ID`, `SKU`): `Text` (`type text`) — never `Whole Number`, to preserve leading zeros.

---

## 4. Power Query (M) Cleaning Checklist (Manual Steps in Power BI)

1. **Connect to `AdventureWorks Sales.xlsx`** via `Get Data -> Excel Workbook` and select all 7 `_data` sheets.
2. **Rename Queries** to `Fact_Sales`, `Dim_SalesOrder`, `Dim_Date`, `Dim_Product`, `Dim_Customer`, `Dim_Reseller`, `Dim_SalesTerritory`.
3. **In `Fact_Sales`:**
   - Set `ShipDateKey` data type to `Whole Number` (preserves `null` for the `2,113` unshipped orders).
   - Set monetary columns to `Fixed Decimal Number`.
   - Optionally remove or hide `Unit Price Discount Pct` (constant `0`).
4. **In `Dim_Product`:**
   - Replace `null` in `Color` with `"Not Applicable"` so report slicers do not display `(Blank)`.
5. **In `Dim_Date`:**
   - Ensure `Date` is `Date` type and mark `Dim_Date` as the **Date Table** using `Dim_Date[Date]`.
   - Configure **Sort by Column**: sort `Dim_Date[Month]` by `Dim_Date[MonthKey]`.
6. **Hide Foreign Keys in Report View:**
   - Hide all `*Key` columns in `Fact_Sales` (except when needed) and surrogate keys in dimensions to keep the Fields pane executive-friendly.
7. **Configure Geographic Data Categories:**
   - Set `Country-Region` / `Country`, `State-Province`, `City`, and `Postal Code` in `Dim_Customer`, `Dim_Reseller`, and `Dim_SalesTerritory` to their respective Power BI **Data Categories** for map visuals.

---

## 5. Day 2 Execution Plan

1. Import `AdventureWorks Sales.xlsx` into Power BI Desktop (`powerbi/ExecView.pbix`).
2. Apply the Power Query steps above and verify 0 errors on refresh.
3. Build the Star Schema in Model View with active and inactive role-playing date relationships.
4. Mark `Dim_Date` as Date Table and configure `Sort by Column` (`Month` -> `MonthKey`).
5. Create a dedicated `_Measures` table to prepare for Day 3 DAX development.
