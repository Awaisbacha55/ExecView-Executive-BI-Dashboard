# ExecView — DAX Measures & KPI Library

All DAX measures are centralized inside the dedicated `_Measures` table in [`powerbi/ExecView.pbix`](../powerbi/ExecView.pbix) (with `Column1` hidden so `_Measures` functions as a clean KPI folder).

---

## 1. Core Financial & Order KPIs

| Measure | DAX Expression | Format | Business Definition |
|---|---|---|---|
| `Total Sales` | `SUM(Fact_Sales[sales_amount])` | Currency, 0 decimals | Net sales revenue across all channels |
| `Total Cost` | `SUM(Fact_Sales[total_product_cost])` | Currency, 0 decimals | Total product cost of goods sold |
| `Total Profit` | `[Total Sales] - [Total Cost]` | Currency, 0 decimals | Gross profit (`Total Sales - Total Cost`) |
| `Profit Margin %` | `DIVIDE([Total Profit], [Total Sales], 0)` | Percentage, 1 decimal | Gross profit margin as a share of net sales |
| `Total Orders` | `DISTINCTCOUNT(Fact_Sales[sales_order])` | Whole number (`#,##0`) | Count of distinct sales orders |
| `Average Order Value` | `DIVIDE([Total Sales], [Total Orders], 0)` | Currency, 0 decimals | Average net revenue per distinct order |

---

## 2. Target & Variance KPIs

| Measure | DAX Expression | Format | Business Definition |
|---|---|---|---|
| `Sales Target` | `IF(ISINSCOPE(Fact_Sales[channel]) || HASONEVALUE(Fact_Sales[channel]), BLANK(), SUM(Fact_Targets[target_sales]))` | Currency, 0 decimals | Independent region-month target; blank on channel rows or when a single channel is filtered because targets are not channel-grained |
| `Target Variance %` | `IF(ISBLANK([Sales Target]), BLANK(), DIVIDE([Total Sales] - [Sales Target], [Sales Target]))` | Percentage, 1 decimal | Actual sales variance against the independent target; blank when the target is unavailable |

`Fact_Targets` is keyed by `sales_territory_key` and month-start `date_key`. It uses prior-fiscal-year same-month sales × `1.10`, with a region fiscal-year average fallback when a same-month basis is missing or zero. Its targets are not product-grained, so product-filtered actuals must not be compared with the full region-month target without a separately allocated product target.

---

## 3. Time Intelligence & Role-Playing Date KPIs

All time-intelligence measures evaluate against `Dim_Date[date]` (active relationship on `Fact_Sales[order_date_key]`), except `Shipped Sales`, which activates the inactive `ship_date_key` relationship.

| Measure | DAX Expression | Format | Business Definition |
|---|---|---|---|
| `Sales MTD` | `TOTALMTD([Total Sales], Dim_Date[date])` | Currency, 0 decimals | Month-to-date net sales |
| `Sales YTD` | `TOTALYTD([Total Sales], Dim_Date[date], "6/30")` | Currency, 0 decimals | Fiscal year-to-date net sales (June 30 fiscal year-end) |
| `Sales PY` | `CALCULATE([Total Sales], SAMEPERIODLASTYEAR(Dim_Date[date]))` | Currency, 0 decimals | Prior-year net sales for the same period |
| `Sales YoY %` | `IF(HASONEVALUE(Dim_Date[fiscal_year]), DIVIDE([Total Sales] - [Sales PY], [Sales PY]), BLANK())` | Percentage, 1 decimal | Year-over-year net sales growth rate; blank unless one fiscal year is in context |
| `Profit YTD` | `TOTALYTD([Total Profit], Dim_Date[date], "6/30")` | Currency, 0 decimals | Fiscal year-to-date gross profit (June 30 fiscal year-end) |
| `Profit PY` | `CALCULATE([Total Profit], SAMEPERIODLASTYEAR(Dim_Date[date]))` | Currency, 0 decimals | Prior-year gross profit for the same period |
| `Profit YoY %` | `DIVIDE([Total Profit] - [Profit PY], [Profit PY])` | Percentage, 1 decimal | Year-over-year gross profit growth rate |
| `Shipped Sales` | `CALCULATE([Total Sales], USERELATIONSHIP(Dim_Date[date_key], Fact_Sales[ship_date_key]))` | Currency, 0 decimals | Sales evaluated by shipment date via `USERELATIONSHIP` |

---

## Time Intelligence Verification

Python calculations against the raw `AdventureWorks Sales.xlsx` workbook match the verified Power BI DAX measures below. Python joins `Sales_data.OrderDateKey` to `Date_data.DateKey`, sums `Sales Amount`, and uses inclusive date ranges. FY2020 YTD is cumulative from July 1 through each quarter-end; Q4 is through the last available sales date, June 15, 2020. Dollar values are rounded to the nearest dollar.

| Measure / comparison | Python (raw workbook) | Power BI DAX (verified) | Result |
|---|---:|---:|---|
| FY2019 equal period (2018-07-01 to 2019-06-15) | $32,894,287 | `Sales PY`: $32,894,287 | Match |
| FY2020 equal period (2019-07-01 to 2020-06-15) | $51,878,275 | `Total Sales`: $51,878,275 | Match |
| Equal-period YoY growth | +57.7% | `Sales YoY %`: +57.7% | Match |
| FY2020 YTD Q1 (through 2019-09-30) | $13,864,317 | `Sales YTD`: $13,864,317 | Match |
| FY2020 YTD Q2 (through 2019-12-31) | $27,409,557 | `Sales YTD`: $27,409,557 | Match |
| FY2020 YTD Q3 (through 2020-03-31) | $39,144,623 | `Sales YTD`: $39,144,623 | Match |
| FY2020 YTD Q4 (through 2020-06-15) | $51,878,275 | `Sales YTD`: $51,878,275 | Match |

The unrounded Python equal-period totals are `$32,894,286.63` (FY2019) and `$51,878,274.54` (FY2020), giving `57.712113%` growth. Q4 is a partial fiscal quarter because the workbook snapshot ends before the June 30 fiscal year-end.

---

## 4. Customer Intelligence KPIs

| Measure | DAX Expression | Format | Business Definition |
|---|---|---|---|
| `New Customers` | Distinct customers whose first purchase falls in the current filter context | Whole number (`#,##0`) | Tracks first-time customer acquisition by fiscal period |
| `Returning Customers` | Distinct active customers in the current period with prior purchase history | Whole number (`#,##0`) | Tracks repeat-buyer retention across fiscal quarters |
