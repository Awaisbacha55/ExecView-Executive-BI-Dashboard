# ExecView — Executive Insights & Recommendations Report

**Dataset Scope:** AdventureWorks Sales (`121,253` order line items across `FY2018`–`FY2020`, spanning `2017-07-01` to `2020-06-15`)

---

## 1. Overall Financial & Target Performance

- **Total Sales:** **`$110M`** (`$109.81M` exact net revenue across Internet and Reseller channels)
- **Total Profit:** **`$13M`**
- **Overall Profit Margin:** **`11.4%`**
- **FY2020 Target Performance:** Using independent regional monthly targets from `Fact_Targets`, FY2020 sales were **`$51.88M`** against a **`$37.48M`** target, a **`+38.4%`** variance. June 2020 is partial because the source ends on June 15.

| FY2020 territory group | Actual sales | Target sales | Target Variance % |
|---|---:|---:|---:|
| **Europe** | $13.22M | $5.47M | **+141.6%** |
| **Pacific** | $5.73M | $2.44M | **+134.7%** |
| **North America** | $32.92M | $29.56M | **+11.4%** |

Variance is calculated as `(actual sales - target sales) / target sales`. The target table uses prior-fiscal-year same-month actual sales × `1.10` by region; where same-month basis sales are absent, it uses that region's average monthly sales in the basis fiscal year.
Because the target is only region-month-grained, these results use unfiltered product sales; a product-filtered view such as Mountain Bikes must not be compared with the full regional target.

---

## 2. Product Category Concentration

Revenue is heavily concentrated in a single product line:

| Product Category | Total Sales | Share of Total Revenue (Approx.) |
|---|---:|---:|
| **Bikes** | **`$95M`** | ~86% |
| **Components** | **`$12M`** | ~11% |
| **Clothing** | **`$2M`** | ~2% |
| **Accessories** | **`$1M`** | ~1% |

- **Key Observation:** Bikes drive the overwhelming majority of top-line revenue (`$95M`), while lower-priced Accessories and Clothing represent a small fraction of total sales despite strong attach potential. In the *Region & Product Detail* drill-through, select Reseller clothing/accessory SKUs (e.g., *AWC Logo Cap*, *Long-Sleeve Logo Jersey*) even show negative line margins (`-10.0%`), whereas direct Internet bike sales consistently achieve `39%`–`44%` margins.

---

## 3. Regional Performance & Channel Mix

### Top Performing Regions
1. **Southwest:** **`$24M`** (No. 1 revenue-generating region)
2. **Canada:** **`$16M`**
3. **Northwest:** **`$16M`**
4. **Australia:** **`$11M`**
5. **Central, Southeast, United Kingdom:** **`$8M`** each (`United Kingdom` at `$7.7M` in Europe view)
6. **France & Northeast:** **`$7M`** each (`France` at `$7.3M`)
7. **Germany:** **`$5M`** (`$4.9M`)

### Channel Mix & Margin Divergence (`Internet` vs. `Reseller`)
- **Reseller (B2B):** Drives the majority of volume (`$26.49M` in the deep-dive matrix slice) but operates at a thin **`5.4%` Profit Margin** (ranging from `5.1%` in North America to `8.2%` in Europe and Pacific).
- **Internet (D2C):** Generates **`45.4%` Profit Margin** (`45.2%`–`45.4%` across all macro groups), making every incremental Internet dollar **~8x more profitable** than a Reseller dollar.
- **Europe RLS Snapshot:** Under the `Europe` regional manager role, total sales equal **`$20M`**, total profit is **`$4M`**, and profit margin reaches **`17.8%`**—outperforming the company-wide `11.4%` margin due to a stronger Internet share (`$3.07M` Internet vs. `$2.44M` Reseller in the deep-dive slice).

---

## 4. Customer Acquisition & Retention Shift

- **FY2018 – FY2019 Q3:** Quarterly active customer counts remained modest (<1,000 per quarter, predominantly New Customers).
- **FY2020 Q1 – Q4 Expansion:** Active customer volume surged to **4,500–5,500+ customers per quarter** across `FY2020 Q1`–`Q4`, accompanied by a steady rise in **Returning Customers** (growing from ~22% of active customers in `FY2020 Q1` to ~42% by `FY2020 Q4`).
- **Top Customer Concentration:** Top individual Internet customers (*Jordan Turner*, *Willie Xu*, *Nichole Nara*, *Kaitlyn Henderson*, *Margaret He*, etc.) each generate roughly **`$13K`–`$16K`** in lifetime spend, showing healthy dispersion without over-reliance on a single retail buyer.

---

## 5. Actionable Recommendations for Leadership

1. **Shift Marketing & Incentives Toward the Internet (D2C) Channel:**
   - Because Internet sales deliver **`45.4%` gross margin** vs. **`5.4%`** for Reseller sales, shifting even 5–10% of promotional spend toward D2C acquisition and repeat-buyer retention (building on the `FY2020` returning-customer momentum) will disproportionately lift company-wide Profit Margin above `11.4%`.
2. **Audit Negative-Margin Reseller SKUs & Bundle Accessories with Bikes:**
   - Review wholesale pricing and discount tiers on Reseller apparel/accessories showing `-10.0%` margins (e.g., *AWC Logo Cap*, *Long-Sleeve Logo Jersey*), and introduce high-margin D2C accessory/clothing bundles at checkout to raise `Accessories` (`$1M`) and `Clothing` (`$2M`) attach rates on `$95M` in Bike purchases.
3. **Recover North America's Reseller channel and replicate Europe's Q4 expansion:**
   - North America has the smallest positive FY2020 target variance (`+11.4%`) despite the largest regional sales base. Review North American Reseller volume and margins, then investigate Europe's Q4 expansion for repeatable drivers. Germany's May 2020 actual sales of `$407,244` against a `$76,972` target (`+429.1%`) is a strong breakout to examine before assuming it will repeat.
