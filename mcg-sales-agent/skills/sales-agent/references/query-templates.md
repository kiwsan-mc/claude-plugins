# Query templates — Sales Out on `ai.fact_sales_and_stock_daily`

Every template below is T-SQL against the Sales Out fact table. Placeholders in angle brackets are
filled from the anchor (`max_sold_date_synapse`), never typed by hand.

**Companion files:** `data-context.md` (what each table is, and the do-not-combine rule),
`columns/` (the exact column list per table), `tool-table-map.md` (which fixed tool covers which
question).

---

## 0. Rules that apply to every template

| # | Rule | Why |
|---|---|---|
| R1 | **Filter the selling rows.** `Total_Quantity IS NOT NULL AND Total_Quantity > 0` | Selling rows are 1.06% of the table. A "sales" query without this filter describes a stock snapshot (report 86) |
| R2 | **`Margin` = net sales − `Total_COGS`.** Never report `Gross` as profit | `Gross` = net + discount, exact to the cent on 2026-11-30. Printing it as profit overstates profit by the discount |
| R3 | **Discount% divides by `Gross`**, the same denominator every fixed tool uses | `discount / Gross`. Dividing by net gives a different, larger ratio — state which denominator you used |
| R4 | **SUM before dividing** — `SUM(a) / NULLIF(SUM(b), 0)` | Row-level division then averaging produces a different number |
| R5 | **Date filter on `Date_Key`, never wrapped in a function** | Sargable; the table is large |
| R6 | **Stock gets its own aggregate**, never a row-to-row join to sales | 33–34% of selling rows have no stock on the same row (report 86) |
| R7 | **`CAST(... AS float)` before any division** | The fact's money columns are `decimal`; integer division truncates |
| R8 | **`SELECT TOP (n)`**, not `LIMIT` | T-SQL |

About R1: a `SUM` over a sales measure is unaffected by stock-only rows today, because the measure
is NULL on those rows and `SUM` skips NULLs (verified, report 86). The filter is still mandatory: it
is the definition of the sales population, it is what makes `COUNT` and any per-row work correct, and
it keeps the query correct if that NULL pattern ever changes.

Column names are exactly as catalogued in `columns/fact_sales_and_stock_daily.md` — `Date_Key`,
`Price_After_Discount_Exclude_VAT`, `Total_Quantity`, `Total_COGS`, `Gross`, `Margin`. Casing
matters: a guessed name fails.

---

## 1. Freshness

### QT-01 — latest data date and period anchors

**Fixed tool:** `max_sold_date_synapse(limit_rows=1)` — use the tool, not this SQL, unless the tool is
unavailable. It returns `max_date`, `month_start`, `current_fy`, `fy_curr_start`, `fy_prev_start`,
`same_day_prev` in one row.

```sql
SELECT TOP (1)
  CAST(MAX(Date_Key) AS date)                                            AS max_date,
  DATEFROMPARTS(YEAR(MAX(Date_Key)), MONTH(MAX(Date_Key)), 1)             AS month_start,
  DATEADD(YEAR, -1, CAST(MAX(Date_Key) AS date))                          AS same_day_prev
FROM ai.fact_sales_and_stock_daily;
```

**Answer shape:** "ข้อมูลยอดขายล่าสุด ณ วันที่ {max_date}" — no table, no KPI block. The newest day is
provisional until it settles.

**Known value (2026-12-03 measurement):** 2026-12-02. Do not quote it from this file; the tool returns
the live value.

**FY ranges without a calendar:** the anchor tool derives them as
`fy_curr_start = DATEFROMPARTS(CASE WHEN MONTH(max) >= 7 THEN YEAR(max) ELSE YEAR(max)-1 END, 7, 1)`.
Use the returned values. `FY_Year_Text` exists on the fact (`varchar(14)`) but it is text; prefer the
date range.

---

## 2. Company KPIs — net sales, quantity, discount, COGS, margin

### QT-02 — KPI block for one period

**Fixed tool:** `dashboard_kpi_overall_synapse(fy_curr_start, fy_prev_start, max_date, same_day_prev)`
returns the same measures with YoY in one row.

```sql
SELECT
  SUM(CAST(Price_After_Discount_Exclude_VAT AS float))                                   AS net_sales,
  SUM(Total_Quantity)                                                                    AS qty,
  SUM(CAST(Total_Discount_Exclude_VAT AS float))                                          AS discount,
  SUM(CAST(Gross AS float))                                                               AS gross_amount,
  SUM(CAST(Total_COGS AS float))                                                          AS cogs,
  SUM(CAST(Margin AS float))                                                              AS margin_amount,
  SUM(CAST(Margin AS float)) / NULLIF(SUM(CAST(Price_After_Discount_Exclude_VAT AS float)), 0) * 100 AS margin_pct,
  SUM(CAST(Total_Discount_Exclude_VAT AS float)) / NULLIF(SUM(CAST(Gross AS float)), 0) * 100          AS discount_pct
FROM ai.fact_sales_and_stock_daily
WHERE Date_Key BETWEEN '<start>' AND '<end>'
  AND Total_Quantity IS NOT NULL AND Total_Quantity > 0;
```

**Do not label `gross_amount` as profit.** It is the pre-discount sales amount. `margin_amount` is the
gross profit.

**Do not compute ticket or ATV here.** The fact has no invoice key; `Total_Ticket` tracks sold units
almost 1:1 and is not a basket count (tools.yaml description, measured 2026-06).

### QT-03 — KPI by day (daily trend)

**Fixed tool:** none. `dashboard_kpi_overall_synapse` returns the period as one row.

```sql
SELECT Date_Key,
  SUM(CAST(Price_After_Discount_Exclude_VAT AS float)) AS net_sales,
  SUM(Total_Quantity)                                  AS qty
FROM ai.fact_sales_and_stock_daily
WHERE Date_Key BETWEEN '<start>' AND '<end>'
  AND Total_Quantity IS NOT NULL AND Total_Quantity > 0
GROUP BY Date_Key
ORDER BY Date_Key;
```

Name the peak/trough days and any campaign day (9.9, 8.8) you can see in the data.

### QT-04 — YoY comparison, no CTE

**Fixed tools:** `dashboard_kpi_overall_synapse` (company), `regional_sales_yoy_synapse`,
`dashboard_by_channel_synapse`, `discount_margin_by_category_synapse`, `sales_by_gender_synapse`,
`color_trend_synapse`, `top_salesmen_synapse`, `subchannel_breakdown_synapse`.

```sql
SELECT
  SUM(CASE WHEN Date_Key BETWEEN '<fy_curr_start>' AND '<max_date>'      THEN CAST(Price_After_Discount_Exclude_VAT AS float) ELSE 0 END) AS ns_curr,
  SUM(CASE WHEN Date_Key BETWEEN '<fy_prev_start>' AND '<same_day_prev>' THEN CAST(Price_After_Discount_Exclude_VAT AS float) ELSE 0 END) AS ns_prev,
  SUM(CASE WHEN Date_Key BETWEEN '<fy_curr_start>' AND '<max_date>'      THEN Total_Quantity ELSE 0 END)                                 AS qty_curr,
  SUM(CASE WHEN Date_Key BETWEEN '<fy_prev_start>' AND '<same_day_prev>' THEN Total_Quantity ELSE 0 END)                                 AS qty_prev
FROM ai.fact_sales_and_stock_daily
WHERE Date_Key BETWEEN '<fy_prev_start>' AND '<max_date>'
  AND Total_Quantity IS NOT NULL AND Total_Quantity > 0;
```

Apple-to-Apple: `same_day_prev` is exactly one year before `max_date`, so both sides cover the same
number of days. Growth = `(curr − prev) / NULLIF(prev, 0) * 100`.

No CTE: the skill forbids `WITH` in ad-hoc queries. A single scan with conditional `SUM` is one pass.
(The fixed tools use derived tables internally; that is the tool author's query, not yours.)

---

## 3. Channel

### QT-05 — net sales by channel

**Fixed tool:** `dashboard_by_channel_synapse` (also returns YoY and COGS).

```sql
SELECT ISNULL(b.Main_Channel, 'Unknown') AS main_channel,
  SUM(CAST(f.Price_After_Discount_Exclude_VAT AS float)) AS net_sales,
  SUM(f.Total_Quantity)                                  AS qty
FROM ai.fact_sales_and_stock_daily f
LEFT JOIN ai.dim_branch b ON f.Branch_Code_Key = b.Branch_Code_Key
WHERE f.Date_Key BETWEEN '<start>' AND '<end>'
  AND f.Total_Quantity IS NOT NULL AND f.Total_Quantity > 0
GROUP BY ISNULL(b.Main_Channel, 'Unknown')
ORDER BY net_sales DESC;
```

The channel split is **`dim_branch.Main_Channel`**, the same field every fixed tool uses.
`dim_branch.Main_Channel_Text` is a store-type taxonomy (SHOP, CHAIN, LOCAL, SUPER STORE) and never
holds OFFLINE/ONLINE. The fact also carries a `main_channel` column, but its population is
`[MISSING: verified]` — do not use it as the channel source.

### QT-06 — sub-channel breakdown

**Fixed tool:** `subchannel_breakdown_synapse` (`dim_branch.Sub_Channel_Text`).

```sql
SELECT ISNULL(b.Sub_Channel_Text, 'Unknown') AS sub_channel,
  SUM(CAST(f.Price_After_Discount_Exclude_VAT AS float)) AS net_sales
FROM ai.fact_sales_and_stock_daily f
LEFT JOIN ai.dim_branch b ON f.Branch_Code_Key = b.Branch_Code_Key
WHERE f.Date_Key BETWEEN '<start>' AND '<end>'
  AND f.Total_Quantity IS NOT NULL AND f.Total_Quantity > 0
GROUP BY ISNULL(b.Sub_Channel_Text, 'Unknown')
ORDER BY net_sales DESC;
```

### QT-07 — e-commerce platform split

**Fixed tool:** `ecom_platform_breakdown_synapse`. It splits by `dim_branch.Branch_Text` for
`Main_Channel = 'ONLINE'` branches, because `Channel_Store_Sub_2` collapses online branches to
`Other`/`OMNI`. Use the tool; do not re-derive the platform list.

---

## 4. Regional

### QT-08 — net sales by region

**Fixed tool:** `regional_sales_yoy_synapse` — always prefer it. It pre-aggregates by branch, joins
the branch master once, and falls back to `Online` / `Other` when `Regional_Text` is empty.

```sql
SELECT
  CASE WHEN b.Regional_Text IS NULL AND b.Main_Channel = 'ONLINE'  THEN 'Online'
       WHEN b.Regional_Text IS NULL AND b.Main_Channel = 'OFFLINE' THEN 'Other'
       ELSE RTRIM(b.Regional_Text) END AS regional,
  SUM(agg.net_sales) AS net_sales
FROM (
  SELECT f.Branch_Code_Key,
         SUM(CAST(f.Price_After_Discount_Exclude_VAT AS float)) AS net_sales
  FROM ai.fact_sales_and_stock_daily f
  WHERE f.Date_Key BETWEEN '<start>' AND '<end>'
    AND f.Total_Quantity IS NOT NULL AND f.Total_Quantity > 0
  GROUP BY f.Branch_Code_Key
) agg
LEFT JOIN ai.dim_branch b ON agg.Branch_Code_Key = b.Branch_Code_Key
GROUP BY
  CASE WHEN b.Regional_Text IS NULL AND b.Main_Channel = 'ONLINE'  THEN 'Online'
       WHEN b.Regional_Text IS NULL AND b.Main_Channel = 'OFFLINE' THEN 'Other'
       ELSE RTRIM(b.Regional_Text) END
ORDER BY net_sales DESC;
```

**Never group by the fact's per-row `regional` / `regional_text`.** Those labels mix the old and the
new taxonomy, so rows left on an old name read as a large apparent drop that is a regrouping, not
lost sales. Region names are dynamic: read the labels this query returns, and if a requested name is
absent, say the label changed rather than reporting zero.

**Reconcile** the region rows against the company total for the same period before reporting.

### QT-09 — province / district

**Fixed tool:** `geo_district_top_synapse` (top 15 districts, OFFLINE), `dim_branch_list_synapse`
(branch lookup by province).

`dim_branch.Changwat_Th` = province, `dim_branch.Amphoe_Th` = district. Group from the branch master,
never from a fact row.

---

## 5. Product

### QT-10 — top products (category × model)

**Fixed tool:** `top_products_synapse` (top 10, `Level3_Item_Category_Text` + `Article_Model`).

```sql
SELECT TOP (10)
  ISNULL(a.Level3_Item_Category_Text, 'Unknown') AS category,
  ISNULL(a.Article_Model, 'Unknown')             AS model,
  SUM(CAST(f.Price_After_Discount_Exclude_VAT AS float)) AS net_sales,
  SUM(f.Total_Quantity)                                  AS qty,
  SUM(CAST(f.Margin AS float)) / NULLIF(SUM(CAST(f.Price_After_Discount_Exclude_VAT AS float)), 0) * 100 AS margin_pct
FROM ai.fact_sales_and_stock_daily f
JOIN ai.dim_article a ON f.Article_Key = a.Article_Key
WHERE f.Date_Key BETWEEN '<start>' AND '<end>'
  AND f.Total_Quantity IS NOT NULL AND f.Total_Quantity > 0
GROUP BY ISNULL(a.Level3_Item_Category_Text, 'Unknown'), ISNULL(a.Article_Model, 'Unknown')
ORDER BY net_sales DESC;
```

`product` here is the **model** (`Article_Model`), not a product type. Label the column
"รุ่น (Model)".

### QT-11 — top models / model-colours

**Fixed tool:** `top_models_synapse(fy_curr_start, max_date, grain)` with `grain='model'` or
`'model_color'` (top 50, with qty and margin%).

```sql
SELECT TOP (50)
  a.Article_Model_Color AS model_color,      -- grain = 'model_color'
  SUM(CAST(f.Price_After_Discount_Exclude_VAT AS float)) AS net_sales,
  SUM(f.Total_Quantity)                                  AS qty
FROM ai.fact_sales_and_stock_daily f
JOIN ai.dim_article a ON f.Article_Key = a.Article_Key
WHERE f.Date_Key BETWEEN '<start>' AND '<end>'
  AND f.Total_Quantity IS NOT NULL AND f.Total_Quantity > 0
GROUP BY a.Article_Model_Color
ORDER BY net_sales DESC;
```

"จำนวนรุ่น" (what a Thai user means) = **`Article_Model_Color`**. SKU = `Article_Key`. Model without
colour = `Article_Model`. Never swap the three.

### QT-12 — top sizes

**Fixed tool:** none — no size tool exists.

```sql
SELECT TOP (20)
  ISNULL(a.Size, 'Unknown') AS size,
  SUM(CAST(f.Price_After_Discount_Exclude_VAT AS float)) AS net_sales,
  SUM(f.Total_Quantity)                                  AS qty
FROM ai.fact_sales_and_stock_daily f
JOIN ai.dim_article a ON f.Article_Key = a.Article_Key
WHERE f.Date_Key BETWEEN '<start>' AND '<end>'
  AND f.Total_Quantity IS NOT NULL AND f.Total_Quantity > 0
GROUP BY ISNULL(a.Size, 'Unknown')
ORDER BY qty DESC;
```

`Size` lives on `ai.dim_article`. The fact has no size column.

### QT-13 — top colours

**Fixed tool:** `color_trend_synapse` (top 15 `Color_Name` with YoY). It returns `Color` for
`col_tone` because `Color_Tone` is 100% NULL.

### QT-14 — MCL hierarchy drill-down

**Fixed tool:** `mcl_hierarchy_synapse` (Level1–4, net sales, qty, SKU count, model-colour count).
Its counts use `APPROX_COUNT_DISTINCT`; if a count is the answer, re-run it as an exact
`COUNT(DISTINCT ...)` per the skill's exact-count rule.

---

## 6. Sales team, store, sqm

### QT-15 — top salesmen (OFFLINE)

**Fixed tool:** `top_salesmen_synapse` (top 10 by net sales with YoY; no tickets, no qty, no ATV).

```sql
SELECT TOP (10)
  b.Salesman_Employee_Code     AS salesman,
  b.Salesman_Employee_Name     AS salesman_name,
  b.Sales_Manager_Employee_Name AS sales_manager_name,
  SUM(CAST(f.Price_After_Discount_Exclude_VAT AS float)) AS net_sales
FROM ai.fact_sales_and_stock_daily f
JOIN ai.dim_branch b ON f.Branch_Code_Key = b.Branch_Code_Key
WHERE f.Date_Key BETWEEN '<start>' AND '<end>'
  AND f.Total_Quantity IS NOT NULL AND f.Total_Quantity > 0
  AND b.Main_Channel = 'OFFLINE'
  AND b.Salesman_Employee_Name IS NOT NULL
GROUP BY b.Salesman_Employee_Code, b.Salesman_Employee_Name, b.Sales_Manager_Employee_Name
ORDER BY net_sales DESC;
```

Salesman is **branch/area level**, not a till operator: the name comes from the branch master.

### QT-16 — sales per square metre

**Fixed tool:** `sales_per_sqm_top_synapse` (top 5, OFFLINE, `Branch_SQM >= 50`, annualised by
`days_with_data` × `@days_in_month`).

```sql
SELECT TOP (5)
  b.Store_Name AS branch_name,
  b.Branch_SQM AS sqm,
  SUM(CAST(f.Price_After_Discount_Exclude_VAT AS float)) AS net_sales,
  SUM(CAST(f.Price_After_Discount_Exclude_VAT AS float)) / NULLIF(b.Branch_SQM, 0) AS net_sales_per_sqm
FROM ai.fact_sales_and_stock_daily f
JOIN ai.dim_branch b ON f.Branch_Code_Key = b.Branch_Code_Key
WHERE f.Date_Key BETWEEN '<start>' AND '<end>'
  AND f.Total_Quantity IS NOT NULL AND f.Total_Quantity > 0
  AND b.Main_Channel = 'OFFLINE' AND b.Branch_SQM >= 50
GROUP BY b.Store_Name, b.Branch_SQM
ORDER BY net_sales_per_sqm DESC;
```

`Branch_SQM` is **already square metres** — never divide it again. The tool excludes stores under
50 m²; if the user asks about XS stores, say the threshold was applied rather than claiming a
`min_sqm` parameter exists (it does not).

### QT-17 — branch lookup / join-key check

**Fixed tools:** `dim_branch_list_synapse`, `dim_branch_summary_synapse`.

```sql
SELECT COUNT(*) AS rows_per_key, COUNT(DISTINCT Branch_Code_Key) AS distinct_keys
FROM ai.dim_branch;
```

If `rows_per_key` differs from `distinct_keys`, the dimension is not unique on the key and a direct
fact join would fan out. Pre-aggregate the fact by branch and join once (as QT-08/QT-15 do) before
reporting any per-branch money.

---

## 7. Discount and margin

### QT-18 — discount% and margin% by category

**Fixed tool:** `discount_margin_by_category_synapse` (Level3 category, YoY, both ratios).

```sql
SELECT
  ISNULL(a.Level3_Item_Category_Text, 'Unknown') AS category,
  SUM(CAST(f.Total_Discount_Exclude_VAT AS float)) / NULLIF(SUM(CAST(f.Gross AS float)), 0) * 100 AS discount_pct,
  SUM(CAST(f.Margin AS float)) / NULLIF(SUM(CAST(f.Price_After_Discount_Exclude_VAT AS float)), 0) * 100 AS margin_pct
FROM ai.fact_sales_and_stock_daily f
JOIN ai.dim_article a ON f.Article_Key = a.Article_Key
WHERE f.Date_Key BETWEEN '<start>' AND '<end>'
  AND f.Total_Quantity IS NOT NULL AND f.Total_Quantity > 0
GROUP BY ISNULL(a.Level3_Item_Category_Text, 'Unknown')
ORDER BY margin_pct ASC;
```

### QT-19 — margin on a slow-selling or outlier group

Same shape as QT-18 with a `HAVING` on quantity. Two cautions:

- `Total_COGS` is zero on ~1.9% of selling rows, so `Margin` equals net sales there and inflates the
  ratio (report 86). State the zero-cost share if the answer hinges on the margin level.
- If `SUM(Total_COGS)` returns NULL for the period, the margin is **not computable** — say so. Do not
  read NULL as 0.

### QT-20 — pricing / sales-type performance

**Fixed tool:** `pricing_sales_type_synapse` (`dim_article.Sales_Type_Text`: NORMAL, ONE-PRICED,
CLEARANCE; ASP, discount%, margin%).

---

## 8. Member, target, ticket — routed, with no template here

| Question | Why there is no template | Route |
|---|---|---|
| Member vs non-member split | The Sales Out fact has **no member column**. Only `ai.poc_fact_sales_with_crm` has a member key, and it is the CRM agent's surface | **mcg-crm-agent** (`member_kpi_overview_synapse`, `member_by_channel_synapse`) |
| Member tier, RFM, frequency, member discount, member return | Same table, deeper CRM attributes | **mcg-crm-agent** |
| Ticket count / ATV / UPT | No invoice key on the fact. `Total_Ticket` tracks sold units almost 1:1 (2026-06: 557,208 vs 552,651), so it is not a basket count | **mcg-crm-agent** (the only allowlisted table with an invoice key) |
| Target, achievement %, GP vs target | No target table in `retail_sales_synapse_tools`. Target is `ai.dim_target_main_lines`, branch-day only, incl-VAT denominator | **mcg-target-agent** (`sales_target_vs_actual_synapse`) |
| Stock on hand, stock aging, stock movement | Different domain and a different row population on the same fact | **mcg-inventory-agent** (`stock_on_hand_synapse`, `fact_MB52`) |
| PO / STO / receiving | Sales In, not Sales Out | **mcg-inventory-agent** (`po_summary_synapse`) |

**If the user insists on a member split from Sales Out**, the answer is: the Sales Out source does
not carry membership; the member split comes from a different dataset with a different branch scope
and no COGS, so it is reported separately and labelled. Do not approximate one from the other.

---

## 9. Stock — separate aggregate only

### QT-21 — stock series for a period (separate from sales)

**Fixed tools:** `stock_daily_trend_synapse`, `stock_on_hand_synapse` (inventory toolset — not in this
plugin's allowlist). Use the fact's stock columns only when a Sales Out answer needs a coarse
stock context.

```sql
SELECT Date_Key,
  SUM(Stock_Quantity)         AS stock_qty_balance,
  SUM(Stock_Balance_Quantity) AS stock_balance_qty
FROM ai.fact_sales_and_stock_daily
WHERE Date_Key BETWEEN '<start>' AND '<end>'
  AND Stock_Quantity IS NOT NULL
GROUP BY Date_Key
ORDER BY Date_Key;
```

**No selling-row filter here** — this template deliberately reads the stock population. Never mix the
two filters in one statement without labelling which part is which.

`Stock_Quantity` = balance basis. `Stock_Balance_Quantity` is populated on the same rows (report 86
S4). The `Stock_Total_*` measures do **not** exist on this fact (they exist on `fact_MB52` and
`fact_stock_month_ending`), so a "total basis" figure cannot be produced from the fact.

### QT-22 — sales and stock side by side (coarse grain)

Two independent aggregates joined on branch — **not** a row-level join.

```sql
SELECT s.Branch_Code_Key, s.net_sales, k.stock_qty
FROM (
  SELECT Branch_Code_Key, SUM(CAST(Price_After_Discount_Exclude_VAT AS float)) AS net_sales
  FROM ai.fact_sales_and_stock_daily
  WHERE Date_Key BETWEEN '<start>' AND '<end>'
    AND Total_Quantity IS NOT NULL AND Total_Quantity > 0
  GROUP BY Branch_Code_Key
) s
LEFT JOIN (
  SELECT Branch_Code_Key, SUM(Stock_Quantity) AS stock_qty
  FROM ai.fact_sales_and_stock_daily
  WHERE Date_Key = '<end>' AND Stock_Quantity IS NOT NULL
  GROUP BY Branch_Code_Key
) k ON s.Branch_Code_Key = k.Branch_Code_Key
ORDER BY s.net_sales DESC;
```

A `LEFT JOIN` keeps branches that sold but carried no stock on the row. A row-level join on
(`Date_Key`, `Article_Key`, `Branch_Code_Key`) would drop 33–34% of selling rows.

---

## 10. Counts

### QT-23 — exact counts (SKU, model-colour, branches)

Fixed tools return `APPROX_COUNT_DISTINCT`. If a count **is the answer**, re-run it exactly:

```sql
SELECT
  COUNT(DISTINCT f.Article_Key)             AS sku_count,
  COUNT(DISTINCT a.Article_Model_Color)     AS model_color_count,
  COUNT(DISTINCT f.Branch_Code_Key)         AS branch_count
FROM ai.fact_sales_and_stock_daily f
JOIN ai.dim_article a ON f.Article_Key = a.Article_Key
WHERE f.Date_Key BETWEEN '<start>' AND '<end>'
  AND f.Total_Quantity IS NOT NULL AND f.Total_Quantity > 0;
```

State the unit and the filter: "12,450 SKU ที่ขายได้ในช่วง…" is different from "12,450 SKU ในข้อมูล
สินค้า". Sales counts are period-filtered; master counts are not.

---

## 11. Column migration map — old snapshot name → Sales Out source

Use this when an older skill, template, or draft names a snapshot/Postgres column. `—` means the
metric does not exist on the Sales Out source.

| Old name (snapshot / Postgres) | Sales Out equivalent | Note |
|---|---|---|
| `sold_date` | `Date_Key` | fact date column |
| `total_exc_vat_price` | `Price_After_Discount_Exclude_VAT` | net sales |
| `total_inc_vat_price` | `Price_After_Discount_Exclude_VAT × 1.07` | not stored; the fact is excl VAT only |
| `total_quantity` | `Total_Quantity` | pieces |
| `cogs` | `Total_COGS` | cost basis `[MISSING]` (standard vs moving) |
| `total_discount_amount` | `Total_Discount_Exclude_VAT` | discount amount |
| `price_sign` (list price) | `Gross` | `Gross` = net + discount, not list price |
| margin (derived) | `Margin` | = net − `Total_COGS` |
| `ticket_count` | — | no invoice key; `Total_Ticket` is not a basket count |
| `member_count`, `member_type`, `member_group`, `member_generation` | — | CRM domain |
| `item_code` | `f.Article_Key` | SKU |
| `model` | `a.Article_Model` | via `dim_article` |
| `model_color` | `a.Article_Model_Color` | via `dim_article` |
| `size`, `color`, `col_name`, `col_tone` | `a.Size`, `a.Color`, `a.Color_Name` | via `dim_article`; `Color_Tone` is NULL |
| `category`, `product`, `gender` | `f.category`, `f.product`, `f.gender` | present on the fact (coarse) |
| `article_description` | `a.Article_Text` | via `dim_article` |
| `brand_name` | `a.Brand_Text` | via `dim_article` |
| `mcl1_text` … `mcl5_text` | `a.Level1…Level5_*_Text` | via `dim_article` |
| `product_group_text`, `sub_brand_text` | `f.product_group_text_2`, `f.sub_brand_text` | fact carries a subset |
| `sales_type_desc` | `a.Sales_Type_Text` | via `dim_article` |
| `vendor_no`, `vendor_name` | `a.Vendor_No`, `a.Vendor_Name` | via `dim_article` |
| `branch_code` | `f.Branch_Code_Key` | join `dim_branch.Branch_Code_Key` |
| `branch_name` | `b.Store_Name` | via `dim_branch` |
| `main_channel`, `channel_store`, `channel_store_sub_2` | `b.Main_Channel`, `b.Channel_Store`, `b.Channel_Store_Sub_2` | via `dim_branch` (fact has an unverified `main_channel`) |
| `region_analysis`, `regional_text` | `b.Regional_Text` | via `dim_branch`; dynamic labels |
| `changwat_t`, `amphoe_t`, `tambon_t` | `b.Changwat_Th`, `b.Amphoe_Th`, `b.Tambon_Th` | via `dim_branch` |
| `cluster`, `space_range` | `b.Cluster`, `b.Space_Range` | via `dim_branch` |
| `new_sqm` | `b.Branch_SQM` | already m² |
| `salesman_name`, `sales_manager_name`, `head_sales_name` | `b.Salesman_Employee_Name`, `b.Sales_Manager_Employee_Name`, `b.Head_Sales_Employee_Name` | via `dim_branch`, OFFLINE only |
| `status_text`, `open_date`, `closing_date` | `b.Status_Text`, `b.Open_Date`, `b.Closing_Date` | via `dim_branch` |
| `fy_year` (bigint) | `FY_Year_Text` (varchar) or derive from `Date_Key` | prefer the date range |

---

## 12. Templates that cannot be ported

| Metric | Why | Disposition |
|---|---|---|
| Ticket count, ATV, UPT | No invoice/ticket key on the fact; `Total_Ticket` is a unit-like counter | Route to mcg-crm-agent |
| Member vs non-member share, member ATV/UPT | No member key on the fact | Route to mcg-crm-agent, label the different branch scope and missing COGS |
| Target / achievement / GP vs target | No target table or target tool in this toolset | Route to mcg-target-agent |
| List price (`price_sign`) exact | The fact has `Gross` (net + discount), not list price; the product master has `Tag_Price`/`Selling_Price` per article, not per sale | Do not report a Sales Out list-price total |
| Incl-VAT sales total | The fact stores excl-VAT sales only; ×1.07 is a conversion, not data | If needed, label the ×1.07 conversion explicitly |
| Rows per cell / average basket | The fact has one row per day × article × branch, so "rows" is not a basket | Not a basket metric |
| Stock total basis (`Stock_Total_*`) | Not on this fact | Inventory domain (`fact_MB52`, `fact_stock_month_ending`) |
| Snapshot-vs-fact reconciliation | Different objects and populations | Never present as a reconciliation |
