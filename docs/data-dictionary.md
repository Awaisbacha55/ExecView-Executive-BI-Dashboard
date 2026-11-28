# Data Dictionary — AdventureWorks Sales Workbook

This data dictionary documents all **54 columns** discovered across the **7 worksheets** of `AdventureWorks Sales.xlsx`. Descriptions marked *(Inferred)* are deduced from column names, sample values, and AdventureWorks schema conventions and should be verified against business stakeholders if needed.

---

## 1. `Sales_data` (121,253 rows × 15 columns)

| Column Name | Raw Type | Nulls | Unique | Description |
|---|---|---:|---:|---|
| `SalesOrderLineKey` | `int64` | 0 | 121,253 | Primary key uniquely identifying each sales order line item. |
| `ResellerKey` | `int64` | 0 | 636 | Foreign key to `Reseller_data`. Value `-1` indicates an Internet (non-reseller) sale. |
| `CustomerKey` | `int64` | 0 | 18,485 | Foreign key to `Customer_data`. Value `-1` indicates a Reseller (B2B) sale. |
| `ProductKey` | `int64` | 0 | 350 | Foreign key to `Product_data`. |
| `OrderDateKey` | `int64` | 0 | 1,081 | Foreign key to `Date_data.DateKey` (`YYYYMMDD`) for order placement date. |
| `DueDateKey` | `int64` | 0 | 1,081 | Foreign key to `Date_data.DateKey` (`YYYYMMDD`) for order due date. |
| `ShipDateKey` | `float64` | 2,113 | 1,074 | Foreign key to `Date_data.DateKey` (`YYYYMMDD`) for shipment date; NULL for unshipped orders (`2020-06-09` to `2020-06-15`). |
| `SalesTerritoryKey` | `int64` | 0 | 10 | Foreign key to `Sales Territory_data`. |
| `Order Quantity` | `int64` | 0 | 41 | Number of units ordered on the line item (min `1`, max `44`). |
| `Unit Price` | `float64` | 0 | 275 | Selling price per unit before line-level adjustments. |
| `Extended Amount` | `float64` | 0 | 1,444 | Gross line amount (`Order Quantity × Unit Price`) *(Inferred — verified against sample rows)*. |
| `Unit Price Discount Pct` | `int64` | 0 | 1 | Discount percentage field; constant `0` across all rows in this extract. |
| `Product Standard Cost` | `float64` | 0 | 125 | Standard unit cost of the product at the time of sale. |
| `Total Product Cost` | `float64` | 0 | 1,453 | Total cost of goods sold for the line item (`Order Quantity × Product Standard Cost`) *(Inferred)*. |
| `Sales Amount` | `float64` | 0 | 1,464 | Net sales revenue for the line item after any line/volume discounts *(Inferred; differs from `Extended Amount` on 3,282 rows)*. |

---

## 2. `Sales Order_data` (121,253 rows × 4 columns)

| Column Name | Raw Type | Nulls | Unique | Description |
|---|---|---:|---:|---|
| `Channel` | `str` | 0 | 2 | Sales channel: `Internet` (60,398 rows) or `Reseller` (60,855 rows). |
| `SalesOrderLineKey` | `int64` | 0 | 121,253 | Primary key (1-to-1 with `Sales_data.SalesOrderLineKey`). |
| `Sales Order` | `str` | 0 | 31,455 | Sales order header identifier (e.g., `SO43659`). |
| `Sales Order Line` | `str` | 0 | 121,253 | Human-readable order line label (e.g., `SO43659 - 1`). |

---

## 3. `Date_data` (1,461 rows × 7 columns)

| Column Name | Raw Type | Nulls | Unique | Description |
|---|---|---:|---:|---|
| `DateKey` | `int64` | 0 | 1,461 | Integer surrogate date key in `YYYYMMDD` format (`20170701`–`20210630`). |
| `Date` | `datetime64[us]` | 0 | 1,461 | Calendar date (`2017-07-01` to `2021-06-30`). |
| `Fiscal Year` | `str` | 0 | 4 | AdventureWorks fiscal year label (`FY2018`–`FY2021`, July–June fiscal calendar). |
| `Fiscal Quarter` | `str` | 0 | 16 | Fiscal year and quarter label (e.g., `FY2018 Q1`). |
| `Month` | `str` | 0 | 48 | Year-month display label (e.g., `2017 Jul`). |
| `Full Date` | `str` | 0 | 1,461 | Formatted full date display string (e.g., `2017 Jul, 01`). |
| `MonthKey` | `int64` | 0 | 48 | Numeric `YYYYMM` sort key (`201707`–`202106`) for sorting `Month`. |

---

## 4. `Product_data` (397 rows × 9 columns)

| Column Name | Raw Type | Nulls | Unique | Description |
|---|---|---:|---:|---|
| `ProductKey` | `int64` | 0 | 397 | Surrogate primary key for product (and SCD Type 2 historical versions). |
| `SKU` | `str` | 0 | 295 | Stock Keeping Unit / product number (e.g., `FR-R92B-58`). |
| `Product` | `str` | 0 | 295 | Product name. |
| `Standard Cost` | `float64` | 0 | 134 | Standard manufacturing/purchase cost per unit. |
| `Color` | `str` | 56 | 9 | Product color; `56` missing values occur in `Components` (32) and `Accessories` (24). |
| `List Price` | `float64` | 0 | 120 | Catalog list price per unit. |
| `Model` | `str` | 0 | 119 | Product model family (e.g., `HL Road Frame`, `Sport-100`). |
| `Subcategory` | `str` | 0 | 37 | Product subcategory (e.g., `Road Frames`, `Helmets`). |
| `Category` | `str` | 0 | 4 | Top-level product category (`Accessories`, `Bikes`, `Clothing`, `Components`). |

---

## 5. `Customer_data` (18,485 rows × 7 columns)

| Column Name | Raw Type | Nulls | Unique | Description |
|---|---|---:|---:|---|
| `CustomerKey` | `int64` | 0 | 18,485 | Surrogate primary key (`-1` = `[Not Applicable]` sentinel for Reseller orders; `11000`–`29483` for individuals). |
| `Customer ID` | `str` | 0 | 18,485 | Business customer identifier (e.g., `AW00011000`) or `[Not Applicable]`. |
| `Customer` | `str` | 0 | 18,401 | Customer full name (not unique due to shared names). |
| `City` | `str` | 0 | 270 | Customer city. |
| `State-Province` | `str` | 0 | 54 | Customer state or province. |
| `Country-Region` | `str` | 0 | 7 | Customer country/region. |
| `Postal Code` | `str` | 0 | 324 | Customer postal/ZIP code (stored as text to preserve leading zeros and alphanumeric codes). |

---

## 6. `Reseller_data` (702 rows × 8 columns)

| Column Name | Raw Type | Nulls | Unique | Description |
|---|---|---:|---:|---|
| `ResellerKey` | `int64` | 0 | 702 | Surrogate primary key (`-1` = `[Not Applicable]` sentinel for Internet orders; `1`–`701` for resellers). |
| `Reseller ID` | `str` | 0 | 702 | Business reseller identifier (e.g., `AW00000001`) or `[Not Applicable]`. |
| `Business Type` | `str` | 0 | 4 | Reseller channel classification (e.g., `Value Added Reseller`, `Specialty Bike Shop`, plus `[Not Applicable]`). |
| `Reseller` | `str` | 0 | 700 | Reseller business name. |
| `City` | `str` | 0 | 452 | Reseller city. |
| `State-Province` | `str` | 0 | 66 | Reseller state or province. |
| `Country-Region` | `str` | 0 | 7 | Reseller country/region. |
| `Postal Code` | `str` | 0 | 502 | Reseller postal/ZIP code (text). |

---

## 7. `Sales Territory_data` (11 rows × 4 columns)

| Column Name | Raw Type | Nulls | Unique | Description |
|---|---|---:|---:|---|
| `SalesTerritoryKey` | `int64` | 0 | 11 | Primary key (`1`–`11`). Note: `11` (`Corporate HQ`) has `0` sales rows. |
| `Region` | `str` | 0 | 11 | Territory region name (e.g., `Northwest`, `Northeast`, `Central`). |
| `Country` | `str` | 0 | 7 | Territory country (e.g., `United States`). |
| `Group` | `str` | 0 | 4 | Territory macro-region group (e.g., `North America`). |
