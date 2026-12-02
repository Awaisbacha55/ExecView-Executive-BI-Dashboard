# ExecView — Executive Sales & Business Intelligence Dashboard

An end-to-end, executive-grade Business Intelligence solution built on the **AdventureWorks Sales** dataset, combining reproducible Python data auditing and preparation with a Power BI star-schema semantic model and interactive executive reporting.

---

## Business Problem

Executive leadership needs a single, trustworthy view of multi-year commercial performance across both **Internet (Direct-to-Consumer)** and **Reseller (B2B)** sales channels. Raw transactional exports alone do not answer strategic questions around:

- Revenue, gross margin, and order volume trends across fiscal years and quarters.
- Channel profitability (`Internet` vs. `Reseller`) and regional territory performance.
- Product category, subcategory, and SKU-level margin drivers.
- Customer and reseller concentration, repeat purchasing, and fulfillment/shipping lag.

## Project Objectives

1. **Data Reliability:** Audit and validate all source tables for completeness, key integrity, and business-rule consistency before modeling.
2. **Star-Schema Modeling:** Build a clean, scalable Power BI dimensional model (`Sales_data` fact table + conformed dimensions + role-playing date relationships).
3. **Executive KPIs & DAX:** Implement standardized time-intelligence, margin, and channel-performance DAX measures.
4. **Decision-Ready Dashboards:** Deliver executive overview, sales & product performance, and customer/reseller analytics pages with drill-through, custom tooltips, and Row-Level Security (RLS).

## Dataset Information

- **Source File:** `AdventureWorks Sales.xlsx` (14.32 MB, 7 worksheets)
- **Date Coverage:** Transactions from `2017-07-01` to `2020-06-15`; calendar dimension (`Date_data`) spans `2017-07-01` to `2021-06-30` (4 fiscal years: `FY2018`–`FY2021`).
- **Total Fact Rows:** `121,253` sales order line items (`60,398` Internet + `60,855` Reseller).
- **Note on Redistribution:** Raw Excel data and generated clean CSVs are excluded from Git via `.gitignore` to keep the repository lightweight and respect dataset licensing.

## Technology Stack

- **Data Audit & Preparation:** Python 3.12, Pandas 3.1.1, OpenPyXL 3.1.5, `uv`
- **BI & Semantic Modeling:** Power BI Desktop, Power Query (M), DAX
- **Version Control:** Git, GitHub

## Project Structure

```text
Executive Sales & Business Intelligence Dashboard/
├── README.md
├── .gitignore
├── data/
│   ├── README.md
│   ├── raw/                  # Untouched source Excel workbook (gitignored)
│   └── processed/            # Reproducible cleaned CSVs (gitignored)
├── docs/
│   ├── day1-data-audit.md    # Detailed Day 1 data audit & quality findings
│   ├── data-dictionary.md    # Column-level schema & definitions
│   ├── dax-measures.md       # Centralized _Measures DAX KPI library (Day 3)
│   ├── powerbi-prep-plan.md  # Power Query & Day 2 star-schema modeling plan
│   ├── project-progress.md   # 6-day delivery tracker
│   └── star-schema.md        # Verified Day 2 Star Schema documentation
├── powerbi/                  # Power BI (.pbix) model (ExecView.pbix)
├── reports/
│   ├── audit_summary.csv     # Table-level audit metrics
│   ├── audit_columns.csv     # Column-level profiling metrics
│   ├── audit_report.json     # Full structured audit output
│   └── preparation_manifest.json
├── screenshots/              # Dashboard captures (Day 4+)
└── scripts/
    ├── data_audit.py         # Reusable Excel workbook profiler
    └── data_preparation.py   # Reproducible cleaning & CSV export pipeline
```

## Day 1 Progress

- Audited all 7 worksheets (`263,562` total rows across all sheets; `54` columns total) using [`scripts/data_audit.py`](scripts/data_audit.py).
- Verified zero duplicate rows across all 7 tables and identified exact missing-value patterns (`2,113` unshipped `ShipDateKey` nulls in `Sales_data` and `56` missing `Color` values in `Product_data`).
- Confirmed sentinel key behavior (`-1` = `[Not Applicable]`) for cross-channel rows (`Internet` vs. `Reseller`).
- Built [`scripts/data_preparation.py`](scripts/data_preparation.py) to generate reproducible cleaned CSVs without altering raw data.
- Documented the data dictionary, Power Query transformation steps, and Day 2 star-schema blueprint.

## Day 2 Progress

- Built the Power BI Star Schema in [`powerbi/ExecView.pbix`](powerbi/ExecView.pbix) (`Fact_Sales` with `121,253` rows + 5 conformed dimensions).
- Merged `channel` and `sales_order` from `Dim_SalesOrder` into `Fact_Sales` in Power Query and disabled `Dim_SalesOrder` load to eliminate `1:1` bi-directional filtering.
- Configured `1:*` single-direction relationships (`Dimension -> Fact`), including active (`order_date_key`) and inactive (`due_date_key`, `ship_date_key`) role-playing date relationships, marked `Dim_Date` as the official Date Table, and documented the model in [`docs/star-schema.md`](docs/star-schema.md).

## Day 3 Progress

- Built and verified all 13 core financial, order, time-intelligence, and role-playing date DAX measures inside the `_Measures` table in [`powerbi/ExecView.pbix`](powerbi/ExecView.pbix) (with `Column1` hidden).
- Documented every measure, DAX expression, and number format in [`docs/dax-measures.md`](docs/dax-measures.md).
- **Next Up:** Day 4 — Executive Overview & Sales Analysis Dashboard design and visuals.

## Planned Dashboard Features

- **Executive Overview:** Revenue, Gross Profit, Gross Margin %, Orders, YoY growth KPIs, and fiscal trendlines.
- **Sales & Product Performance:** Channel comparison (`Internet` vs. `Reseller`), Territory/Country breakdown, Category/Subcategory margin matrix.
- **Customer & Reseller Analytics:** Top customers/resellers, geographic distribution, order frequency, and drill-through order details.
- **Governance & UX:** Custom report-page tooltips, bookmark navigation, and Row-Level Security (RLS) by Sales Territory Group.

## Future Development Roadmap

- **Day 2:** Star-schema modeling in Power BI Desktop (`Sales_data` + 6 dimensions, active/inactive date relationships).
- **Day 3:** Core and time-intelligence DAX measure library (`YoY %`, `MoM %`, `Margin %`, `YTD`, `Shipping Lag`).
- **Day 4:** Executive Overview & Sales Analysis report pages.
- **Day 5:** Customer/Reseller Analytics, drill-through, custom tooltips, and RLS.
- **Day 6:** UI polish, performance tuning, Power BI Service publishing, and portfolio walkthrough.
