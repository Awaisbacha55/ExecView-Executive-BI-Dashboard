# Day 3 — DAX Measures & KPI Library

All **13 core DAX measures** are centralized inside a dedicated `_Measures` table in [`powerbi/ExecView.pbix`](../powerbi/ExecView.pbix), with the placeholder `Column1` hidden so `_Measures` appears as a clean measure-only KPI container in the Fields pane.

---

## 1. Core Financial & Order KPIs

| Measure | DAX Expression | Format | Notes |
|---|---|---|---|
| `Total Sales` | `SUM(Fact_Sales[sales_amount])` | Currency, 0 decimals | Net sales revenue |
| `Total Cost` | `SUM(Fact_Sales[total_product_cost])` | Currency, 0 decimals | Total product cost of goods sold |
| `Total Profit` | `[Total Sales] - [Total Cost]` | Currency, 0 decimals | Gross profit |
| `Profit Margin %` | `DIVIDE([Total Profit], [Total Sales], 0)` | Percentage, 1 decimal | Gross profit margin % |
| `Total Orders` | `DISTINCTCOUNT(Fact_Sales[sales_order])` | Whole number (`#,##0`) | Unique orders (`sales_order` merged from `Dim_SalesOrder`) |
| `Average Order Value` | `DIVIDE([Total Sales], [Total Orders], 0)` | Currency, 0 decimals | Revenue per distinct order |

---

## 2. Time Intelligence & Role-Playing Date KPIs

All time-intelligence measures evaluate against the official Date Table (`Dim_Date[date]`, active relationship on `Fact_Sales[order_date_key]`), except `Shipped Sales`, which explicitly activates the inactive `ship_date_key` relationship.

| Measure | DAX Expression | Format | Notes |
|---|---|---|---|
| `Sales PY` | `CALCULATE([Total Sales], SAMEPERIODLASTYEAR(Dim_Date[date]))` | Currency, 0 decimals | Prior-year sales |
| `Sales YoY %` | `DIVIDE([Total Sales] - [Sales PY], [Sales PY])` | Percentage, 1 decimal | Year-over-year sales growth % |
| `Sales YTD` | `TOTALYTD([Total Sales], Dim_Date[date])` | Currency, 0 decimals | Year-to-date sales |
| `Profit PY` | `CALCULATE([Total Profit], SAMEPERIODLASTYEAR(Dim_Date[date]))` | Currency, 0 decimals | Prior-year gross profit |
| `Profit YoY %` | `DIVIDE([Total Profit] - [Profit PY], [Profit PY])` | Percentage, 1 decimal | Year-over-year profit growth % |
| `Profit YTD` | `TOTALYTD([Total Profit], Dim_Date[date])` | Currency, 0 decimals | Year-to-date gross profit |
| `Shipped Sales` | `CALCULATE([Total Sales], USERELATIONSHIP(Dim_Date[date_key], Fact_Sales[ship_date_key]))` | Currency, 0 decimals | Activates inactive ship-date relationship |
