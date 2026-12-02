# Day 2 — Power BI Star Schema Model

This document describes the production **Star Schema** semantic model implemented in [`powerbi/ExecView.pbix`](../powerbi/ExecView.pbix) on Day 2.

---

## 1. Star Schema Diagram

![ExecView Star Schema](../screenshots/star-schema.png)

---

## 2. Model Architecture

### Central Fact Table

- **`Fact_Sales`** (`121,253` rows)
  - Grain: One row per sales order line item (`sales_order_line_key`).
  - **Power Query Optimization:** `channel` and `sales_order` were merged from `Dim_SalesOrder` into `Fact_Sales` via `sales_order_line_key`, and `Dim_SalesOrder` query load was disabled (`Enable Load = Off`) to avoid a `1:1` bi-directional relationship in the semantic model.

### Conformed Dimension Tables (5 Dimensions)

| Dimension Table | Role | Primary Key |
|---|---|---|
| `Dim_Date` | Calendar & Fiscal Time Intelligence (`FY2018`–`FY2021`) | `date_key` |
| `Dim_Product` | Product catalog, categories, subcategories & models | `product_key` |
| `Dim_Customer` | Individual B2C customers (`-1` = `[Not Applicable]` for Reseller channel) | `customer_key` |
| `Dim_Reseller` | B2B resellers (`-1` = `[Not Applicable]` for Internet channel) | `reseller_key` |
| `Dim_SalesTerritory` | Regional, country & macro-group sales territories | `sales_territory_key` |

---

## 3. Relationships

All relationships use **One-to-Many (`1:*`)** cardinality with **Single** cross-filter direction (`Dimension -> Fact`):

| # | Dimension (One) | Fact (Many) | Status | Notes |
|---:|---|---|---|---|
| 1 | `Dim_Date[date_key]` | `Fact_Sales[order_date_key]` | **Active** | Primary time-intelligence axis |
| 2 | `Dim_Date[date_key]` | `Fact_Sales[due_date_key]` | **Inactive** | Activated via `USERELATIONSHIP` |
| 3 | `Dim_Date[date_key]` | `Fact_Sales[ship_date_key]` | **Inactive** | Activated via `USERELATIONSHIP` (preserves `2,113` unshipped nulls) |
| 4 | `Dim_Product[product_key]` | `Fact_Sales[product_key]` | **Active** | Standard product hierarchy filter |
| 5 | `Dim_Customer[customer_key]` | `Fact_Sales[customer_key]` | **Active** | B2C customer filter |
| 6 | `Dim_Reseller[reseller_key]` | `Fact_Sales[reseller_key]` | **Active** | B2B reseller filter |
| 7 | `Dim_SalesTerritory[sales_territory_key]` | `Fact_Sales[sales_territory_key]` | **Active** | Geographic & RLS filter |

---

## 4. Date Table Configuration

- **Official Date Table:** `Dim_Date` is marked as the official Date Table using `Dim_Date[date]`.
- **Chronological Sorting:** `Dim_Date[month]` is sorted by `Dim_Date[month_key]` (`YYYYMM`) so monthly visuals render in chronological order rather than alphabetical order.
