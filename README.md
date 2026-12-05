# ExecView — Executive Sales & Business Intelligence Dashboard (Power BI)

> **Walkthrough Video (2–3 Min Demo):** [Watch on YouTube](https://youtu.be/LzK1zfE0TLY)  
> **Interactive Report:** Download and open `powerbi/ExecView.pbix` in Power BI Desktop (demonstrated in the walkthrough video above)

An end-to-end, executive-grade Business Intelligence solution built on the **AdventureWorks Sales** dataset (`121,253` order line items across `FY2018`–`FY2020`). **ExecView** combines reproducible Python data auditing and preparation with a Power BI Star Schema semantic model, **18+ centralized DAX measures**, interactive drill-through, custom hover tooltips, and **Row-Level Security (RLS)** for regional managers.

---

## Dashboard Preview

![ExecView Executive Overview](docs/images/executive-overview.png)

---

## Problem Statement & Business Objective

Executive leadership needs a single, trustworthy view of multi-year commercial performance across both **Internet (Direct-to-Consumer)** and **Reseller (B2B)** channels. Raw Excel exports do not answer strategic questions around:

- **Profitability vs. Volume:** Which channels, regions, and product categories drive net profit rather than just top-line revenue?
- **Target Attainment:** Where are actual sales lagging behind targets, and how do ordered vs. shipped sales compare?
- **Customer Growth & Retention:** How is the customer base expanding over time between new and returning buyers?
- **Governed Access:** How can regional managers securely view only their assigned territory group?

---

## Data Sources & Star Schema Architecture

- **Source Workbook:** `AdventureWorks Sales.xlsx` (7 worksheets, `121,253` fact rows, `2017-07-01` to `2020-06-15` transactions; `Date_data` spans `2017-07-01` to `2021-06-30`).
- **Data Audit & Preparation:** Audited with [`scripts/data_audit.py`](scripts/data_audit.py) and cleaned reproducibly with [`scripts/data_preparation.py`](scripts/data_preparation.py) (see [`docs/day1-data-audit.md`](docs/day1-data-audit.md) and [`docs/data-dictionary.md`](docs/data-dictionary.md)).
- **Power Query Optimization:** Merged `channel` and `sales_order` from `Dim_SalesOrder` into `Fact_Sales` via `sales_order_line_key` and disabled `Dim_SalesOrder` load to prevent a `1:1` bi-directional relationship.

![ExecView Star Schema Data Model](docs/images/data-model.png)

Full relationship details and Date Table configuration are documented in [`docs/star-schema.md`](docs/star-schema.md).

---

## Data Modeling, DAX Engineering & Governance

- **Star Schema:** `Fact_Sales` (`121,253` rows) is surrounded by 5 conformed dimensions (`Dim_Date`, `Dim_Product`, `Dim_Customer`, `Dim_Reseller`, `Dim_SalesTerritory`) with `1:*` single-direction relationships, plus inactive role-playing date keys (`due_date_key`, `ship_date_key`). The independent monthly `Fact_Targets` table is keyed to `Dim_Date` and `Dim_SalesTerritory`.
- **DAX Measure Library (18+ Measures):** Centralized in `_Measures` across Core Financial KPIs, Target & Variance (`Sales Target`, `Target Variance %`), Time Intelligence (`MTD`, `YTD`, `PY`, `YoY %`, `USERELATIONSHIP` for `Shipped Sales`), and Customer Intelligence (`New Customers`, `Returning Customers`). See [`docs/dax-measures.md`](docs/dax-measures.md).
- **Interactive UX & Governance:**
  - **Drill-Through:** Hidden `Region & Product Detail` page for line-item transaction inspection.
  - **Custom Tooltips:** Hidden `KPI Tooltip` hover page for contextual metric breakdowns.
  - **Row-Level Security (RLS):** Regional manager roles (`North America`, `Europe`, `Pacific`) filtering `Dim_SalesTerritory[group]`.

### Independent Target Measures

`Fact_Targets` contains prior-fiscal-year same-month sales × `1.10` by region and fiscal month. Because it is not channel-grained, `Sales Target` returns blank when a single channel is in context.

```DAX
Sales Target =
IF(
    ISINSCOPE(Fact_Sales[channel]) || HASONEVALUE(Fact_Sales[channel]),
    BLANK(),
    SUM(Fact_Targets[target_sales])
)

Target Variance % =
IF(
    ISBLANK([Sales Target]),
    BLANK(),
    DIVIDE([Total Sales] - [Sales Target], [Sales Target])
)
```

`Fact_Targets` has no product grain, so do not compare product-filtered actual sales with the full region-month target.

---

## Time Intelligence Verification

Python totals from the raw workbook were checked against the Power BI DAX measures. Python joins `Sales_data.OrderDateKey` to `Date_data.DateKey` and sums `Sales Amount`; the equal-period date ranges are inclusive. Fiscal YTD uses a June 30 year-end (`TOTALYTD([Total Sales], Dim_Date[date], "6/30")`). FY2020 YTD checkpoints accumulate from July 1 through each fiscal quarter end, with Q4 ending at the dataset snapshot date, June 15, 2020. Dollar values are rounded to the nearest dollar.

| Measure / comparison | Python (raw workbook) | Power BI DAX (verified) | Result |
|---|---:|---:|---|
| FY2019 equal period (2018-07-01 to 2019-06-15) | $32,894,287 | `Sales PY`: $32,894,287 | Match |
| FY2020 equal period (2019-07-01 to 2020-06-15) | $51,878,275 | `Total Sales`: $51,878,275 | Match |
| Equal-period YoY growth | +57.7% | `Sales YoY %`: +57.7% | Match |
| FY2020 YTD Q1 (through 2019-09-30) | $13,864,317 | `Sales YTD`: $13,864,317 | Match |
| FY2020 YTD Q2 (through 2019-12-31) | $27,409,557 | `Sales YTD`: $27,409,557 | Match |
| FY2020 YTD Q3 (through 2020-03-31) | $39,144,623 | `Sales YTD`: $39,144,623 | Match |
| FY2020 YTD Q4 (through 2020-06-15) | $51,878,275 | `Sales YTD`: $51,878,275 | Match |

Unrounded Python totals are `$32,894,286.63` for FY2019 and `$51,878,274.54` for FY2020; the calculated growth is `57.712113%`. The FY2020 Q4/YTD total reflects the source data ending June 15, not the June 30 fiscal year-end.

---

## Dashboard Walkthrough & Key Visuals

### 1. Executive Performance Overview
Tracks headline KPIs (**`$110M` Total Sales**, **`$13M` Total Profit**, **`11.4%` Profit Margin %**), monthly sales & margin trends, regional revenue leaders (`Southwest $24M`, `Canada $16M`, `Northwest $16M`, `Australia $11M`), and category mix (`Bikes $95M`, `Components $12M`, `Clothing $2M`, `Accessories $1M`).

![Executive Overview](docs/images/executive-overview.png)

### 2. Sales & Product Deep-Dive
Explores sales by product hierarchy, compares actual sales with targets at region-month grain, tracks `Ordered vs. Shipped Sales`, and breaks down `Internet` (`45.4%` margin) vs. `Reseller` (`5.4%` margin) performance by territory group with conditional formatting.

![Sales & Product Deep-Dive](docs/images/sales-deep-dive.png)

### 3. Customer & Geography Analysis
Maps global customer reach by country, visualizes the **FY2020 Q1–Q4** surge in **New vs. Returning Customers**, and ranks the **Top 10 Customers by Total Sales**.

![Customer & Geography Analysis](docs/images/customer-analysis.png)

### 4. Drill-Through: Region & Product Detail
Right-clicking a region or category drills through to transaction-level detail (`date`, `product`, `channel`, `Total Sales`, `Total Profit`, `Profit Margin %`) with a back navigation button.

![Drill-Through Detail](docs/images/drill-through-detail.png)

### 5. Row-Level Security (RLS) Verification
Verified via Power BI Desktop **View as** (`Europe` role): dynamically restricts the report to `United Kingdom ($7.7M)`, `France ($7.3M)`, and `Germany ($4.9M)` (`$20M` Total Sales, `$4M` Total Profit, `17.8%` Profit Margin %).

![RLS View As Europe](docs/images/rls-view-as.png)

---

## Key Findings & Recommendations

- **Channel Margin Gap:** `Internet` delivers **`45.4%`** profit margin vs. **`5.4%`** for `Reseller`—shifting promotional focus toward D2C offers the fastest path to margin expansion.
- **Product Concentration:** `Bikes` account for **`$95M`** (~86% of revenue), while `Accessories` (`$1M`) and `Clothing` (`$2M`) are under-penetrated and include negative-margin (`-10.0%`) Reseller SKUs.
- **Customer Momentum:** Active customers expanded sharply in `FY2020 Q1`–`Q4` (4.5K–5.5K/quarter) with a rising Returning Customer share.

Read the full analysis and 3 leadership recommendations in [`docs/insights-report.md`](docs/insights-report.md).

---

## Repository Structure & How to Run / Test RLS

```text
Executive Sales & Business Intelligence Dashboard/
├── README.md
├── .gitignore
├── data/
│   ├── README.md
│   ├── raw/                        # Raw Excel workbook (gitignored)
│   └── processed/                  # Reproducible cleaned CSVs (gitignored)
├── docs/
│   ├── images/                     # Final Power BI report & model screenshots
│   ├── data-dictionary.md          # 54-column schema & definitions
│   ├── dax-measures.md             # Centralized _Measures DAX KPI library
│   ├── day1-data-audit.md          # Data quality & audit findings
│   ├── insights-report.md          # Executive insights & recommendations
│   ├── powerbi-prep-plan.md        # Power Query & modeling checklist
│   ├── project-progress.md         # Delivery tracker
│   └── star-schema.md              # Star Schema architecture & relationships
├── powerbi/
│   └── ExecView.pbix               # Power BI Desktop report & semantic model
├── reports/
│   ├── audit_summary.csv           # Table-level audit metrics
│   ├── audit_columns.csv           # Column-level profiling metrics
│   ├── audit_report.json           # Full structured audit output
│   └── preparation_manifest.json   # Data preparation manifest
└── scripts/
    ├── data_audit.py               # Reusable Excel workbook profiler
    └── data_preparation.py         # Reproducible cleaning & CSV export pipeline
```

### Reproduce the Python Data Audit & Preparation
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install pandas openpyxl
python scripts/data_audit.py --input "data/raw/AdventureWorks Sales.xlsx" --output-dir "reports"
python scripts/data_preparation.py --input "data/raw/AdventureWorks Sales.xlsx" --processed-dir "data/processed" --reports-dir "reports"
```

### Open the Report & Test RLS in Power BI Desktop
1. Open [`powerbi/ExecView.pbix`](powerbi/ExecView.pbix) in **Power BI Desktop**.
2. Go to **Modeling -> View as** and select **North America**, **Europe**, or **Pacific** to verify dynamic territory filtering.

---

## Limitations & Future Enhancements

- **Snapshot Limitations:** `2,113` orders from `2020-06-09` to `2020-06-15` have null `ShipDateKey` (unshipped as of the export date); `Customer_data` lacks demographic attributes (age, income bracket).
- **Future Enhancements:** Add automated Power BI Service scheduled refresh, dynamic currency conversion, and RFM customer segmentation scoring.
