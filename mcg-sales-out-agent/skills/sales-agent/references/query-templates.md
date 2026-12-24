# Query templates — Sales Out on `ai.daily_sales_snapshot`

Every template below is T-SQL against the Sales Out table, reached through raw
`sales_agent_synapse`. Placeholders in angle brackets are filled from the anchor (QT-01), never
typed by hand.

**Companion files:** `data-context.md` (what each table is, the do-not-combine rule),
`columns/` (the exact column list per table), `tool-table-map.md` (why the fixed tools cannot answer
a Sales Out question).

---

## 0. Rules that apply to every template

| # | Rule | Why |
|---|---|---|
| R1 | **No selling-row filter.** The snapshot holds sales rows only | Unlike the fact table, there are no stock-only rows to exclude (report 88) |
| R2 | **Never dedupe.** Do not `SELECT DISTINCT` or `GROUP BY` the key to "clean" repeated rows | 439,919 rows on 421,548 keys in Nov 2026; the repeats are real rows (report 88) |
| R3 | **Never join 1:1.** Aggregate first, then join at a coarse grain | The key is not unique on either side; a 1:1 join fans out or drops rows |
| R4 | **COGS is NULL from 2026-11-01.** A margin is `[MISSING: cogs not populated 2026-11-01+]`, never 0, never 100%, never the fact table's number | Report 88: 0 of 439,919 rows carry `cogs` in Nov 2026 |
| R5 | **No `margin` or `gross` column exists.** Gross profit = `total_exc_vat_price − cogs`; margin = gross / `total_exc_vat_price` | Report 88 metadata |
| R6 | **`cogs` and `standard_cost_adj` are different bases and are not interchangeable** | 36.58% vs 24.97% of Postgres Nov revenue |
| R7 | **SUM before dividing** — `SUM(a) / NULLIF(SUM(b), 0)` | Row-level division then averaging produces a different number |
| R8 | **Date filter on `sold_date`, never wrapped in a function**; `CAST(... AS float)` before dividing; `SELECT TOP (n)` not `LIMIT` | Sargable; T-SQL |

Column names are exactly as catalogued in `columns/daily_sales_snapshot.md` — `sold_date`,
`total_exc_vat_price`, `total_quantity`, `total_discount_amount`, `cogs`, `standard_cost_adj`,
`utp_count`, `item_code`, `branch_code`. Casing matters.

---

## 1. Freshness and anchors

### QT-01 — latest date and period anchors

**Fixed tool:** **none.** `max_sold_date_synapse` reads the fact table and returns 2026-12-02; it is
**not** the Sales Out anchor. Use this SQL.

```sql
SELECT TOP (1)
  CAST(MAX(sold_date) AS date)                                        AS max_date,
  DATEFROMPARTS(YEAR(MAX(sold_date)), MONTH(MAX(sold_date)), 1)        AS month_start,
  CASE WHEN MONTH(MAX(sold_date)) >= 7 THEN YEAR(MAX(sold_date)) + 1
       ELSE YEAR(MAX(sold_date)) END                                  AS current_fy,
  DATEFROMPARTS(CASE WHEN MONTH(MAX(sold_date)) >= 7 THEN YEAR(MAX(sold_date))
                     ELSE YEAR(MAX(sold_date)) - 1 END, 7, 1)         AS fy_curr_start,
  DATEFROMPARTS(CASE WHEN MONTH(MAX(sold_date)) >= 7 THEN YEAR(MAX(sold_date)) - 1
                     ELSE YEAR(MAX(sold_date)) - 2 END, 7, 1)         AS fy_prev_start,
  DATEADD(YEAR, -1, CAST(MAX(sold_date) AS date))                     AS same_day_prev
FROM ai.daily_sales_snapshot;
```

**Known value (2026-12-03 measurement):** 2026-12-01. Do not quote it from this file; the query
returns the live value.

---

## 2. Company KPIs

### QT-02 — KPI block for one period

**Fixed tool:** **none.** `dashboard_kpi_overall_synapse` reads the fact table — not Sales Out.

```sql
SELECT
  SUM(CAST(total_exc_vat_price AS float))    AS net_sales,
  SUM(CAST(total_quantity AS float))         AS qty,
  SUM(CAST(utp_count AS float))              AS tickets,
  SUM(CAST(total_discount_amount AS float))  AS discount,
  SUM(CAST(price_sign AS float))             AS list_price
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>';
```

### QT-03 — gross profit and margin, with the coverage guard

```sql
SELECT
  SUM(CAST(total_exc_vat_price AS float)) AS net_sales,
  SUM(CAST(cogs AS float))                AS cogs,
  COUNT(cogs)                             AS cogs_rows,
  COUNT(*)                                AS all_rows,
  CASE WHEN COUNT(cogs) = COUNT(*)
       THEN (SUM(CAST(total_exc_vat_price AS float)) - SUM(CAST(cogs AS float)))
            / NULLIF(SUM(CAST(total_exc_vat_price AS float)), 0) * 100
       ELSE NULL END                    AS margin_pct
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>';
```

- `cogs_rows = all_rows` → the margin is usable.
- `cogs_rows = 0` → **`[MISSING: cogs not populated 2026-11-01+]`**. Do not report 0 or 100%.
- `0 < cogs_rows < all_rows` → a partial cost load; report the coverage and do not present the
  margin as complete.

### QT-04 — daily trend

```sql
SELECT sold_date,
  SUM(CAST(total_exc_vat_price AS float)) AS net_sales,
  SUM(CAST(total_quantity AS float))      AS qty,
  SUM(CAST(utp_count AS float))           AS tickets
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY sold_date
ORDER BY sold_date;
```

### QT-05 — YoY, no CTE

```sql
SELECT
  SUM(CASE WHEN sold_date BETWEEN '<fy_curr_start>' AND '<max_date>'      THEN CAST(total_exc_vat_price AS float) ELSE 0 END) AS ns_curr,
  SUM(CASE WHEN sold_date BETWEEN '<fy_prev_start>' AND '<same_day_prev>' THEN CAST(total_exc_vat_price AS float) ELSE 0 END) AS ns_prev,
  SUM(CASE WHEN sold_date BETWEEN '<fy_curr_start>' AND '<max_date>'      THEN CAST(total_quantity AS float) ELSE 0 END)      AS qty_curr,
  SUM(CASE WHEN sold_date BETWEEN '<fy_prev_start>' AND '<same_day_prev>' THEN CAST(total_quantity AS float) ELSE 0 END)      AS qty_prev
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<fy_prev_start>' AND '<max_date>';
```

Apple-to-Apple: `same_day_prev` is exactly one year before `max_date`. Growth =
`(curr − prev) / NULLIF(prev, 0) * 100`. No CTE — the skill forbids `WITH` in ad-hoc queries.

### QT-06 — ATV / UPT

```sql
SELECT
  SUM(CAST(total_exc_vat_price AS float)) / NULLIF(SUM(CAST(utp_count AS float)), 0) AS atv,
  SUM(CAST(total_quantity AS float))      / NULLIF(SUM(CAST(utp_count AS float)), 0) AS upt
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>';
```

`utp_count` is the ticket measure (TM 2026-12-23) — a real receipt count (327,044 in Nov 2026 vs
Postgres 327,038). Negative values occur on return rows; do not filter them out, and do not add a
`CASE WHEN utp_count > 0` guard to the numerator denominator pair — it changes the definition.

---

## 3. Channel

### QT-07 — net sales by channel

**Fixed tool:** **none** (`dashboard_by_channel_synapse` is fact-based).

```sql
SELECT ISNULL(main_channel, 'Unknown') AS main_channel,
  SUM(CAST(total_exc_vat_price AS float)) AS net_sales,
  SUM(CAST(total_quantity AS float))      AS qty,
  SUM(CAST(utp_count AS float))           AS tickets
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY ISNULL(main_channel, 'Unknown')
ORDER BY net_sales DESC;
```

`main_channel` is carried per row and is OFFLINE/ONLINE. Read the values this run returns; do not
carry a channel list from memory.

### QT-08 — sub-channel / store type

```sql
SELECT ISNULL(channel_store_sub_2, channel_store, 'Unknown') AS sub_channel,
  SUM(CAST(total_exc_vat_price AS float)) AS net_sales
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY ISNULL(channel_store_sub_2, channel_store, 'Unknown')
ORDER BY net_sales DESC;
```

`channel_store_sub_2` / `channel_store_sub_3` are the store-type taxonomy. Online platform names can
collapse to `Other`/`OMNI` in some periods; if a platform split is the question, read the branch
dimension or use the e-commerce skill's own method and label the source.

---

## 4. Regional

### QT-09 — net sales by region, from the branch master

**Fixed tool:** **none** (`regional_sales_yoy_synapse` is fact-based).

```sql
SELECT TOP (50)
  CASE WHEN b.Regional_Text IS NULL AND f.main_channel = 'ONLINE'  THEN 'Online'
       WHEN b.Regional_Text IS NULL AND f.main_channel = 'OFFLINE' THEN 'Other'
       ELSE RTRIM(b.Regional_Text) END AS regional,
  SUM(CAST(f.total_exc_vat_price AS float)) AS net_sales
FROM ai.daily_sales_snapshot f
OUTER APPLY (
  SELECT TOP (1) d.Regional_Text
  FROM ai.dim_branch d
  WHERE d.Branch_Code_Key = f.branch_code
  ORDER BY CASE WHEN TRIM(COALESCE(d.Regional_Text, '')) <> '' THEN 0 ELSE 1 END
) b
WHERE f.sold_date BETWEEN '<start>' AND '<end>'
GROUP BY
  CASE WHEN b.Regional_Text IS NULL AND f.main_channel = 'ONLINE'  THEN 'Online'
       WHEN b.Regional_Text IS NULL AND f.main_channel = 'OFFLINE' THEN 'Other'
       ELSE RTRIM(b.Regional_Text) END
ORDER BY net_sales DESC;
```

**Never group by the snapshot's per-row `regional_text`.** Those labels mix the old and the new
taxonomy, so rows left on an old name read as a large apparent drop that is a regrouping, not lost
sales. Region names are dynamic: read the labels this query returns, and if a requested name is
absent, say the label changed rather than reporting zero. Reconcile the region rows against the
company total before reporting.

### QT-10 — province / district

`dim_branch.Changwat_Th` = province, `Amphoe_Th` = district; filter
`dim_branch.Source_File_Code = 'S'` for physical stores. Group from the branch master, never from a
snapshot row.

---

## 5. Product

### QT-11 — top products

**Fixed tool:** **none** (`top_products_synapse` is fact-based).

```sql
SELECT TOP (10)
  ISNULL(category, 'Unknown') AS category,
  ISNULL(product, 'Unknown')  AS product,
  SUM(CAST(total_exc_vat_price AS float)) AS net_sales,
  SUM(CAST(total_quantity AS float))      AS qty
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY ISNULL(category, 'Unknown'), ISNULL(product, 'Unknown')
ORDER BY net_sales DESC;
```

### QT-12 — top models and model-colours

```sql
SELECT TOP (50)
  model_color AS model_color,                 -- "จำนวนรุ่น" = model_color
  SUM(CAST(total_exc_vat_price AS float)) AS net_sales,
  SUM(CAST(total_quantity AS float))      AS qty
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY model_color
ORDER BY net_sales DESC;
```

`item_code` = SKU · `model` = model without colour · `model_color` = **รุ่น-สี** (what a Thai user
means by "จำนวนรุ่น"). Never swap the three.

### QT-13 — top sizes

```sql
SELECT TOP (20)
  ISNULL(size, 'Unknown') AS size,
  SUM(CAST(total_exc_vat_price AS float)) AS net_sales,
  SUM(CAST(total_quantity AS float))      AS qty
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY ISNULL(size, 'Unknown')
ORDER BY qty DESC;
```

### QT-14 — top colours

```sql
SELECT TOP (15)
  ISNULL(col_name, 'Unknown') AS col_name,
  ISNULL(col_tone, 'Unknown') AS col_tone,
  SUM(CAST(total_exc_vat_price AS float)) AS net_sales
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY ISNULL(col_name, 'Unknown'), ISNULL(col_tone, 'Unknown')
ORDER BY net_sales DESC;
```

`size`, `color`, `col_name`, `col_tone` are on the snapshot. `Color_Tone` on `dim_article` is 100%
NULL; the snapshot's `col_tone` is the value to use.

### QT-15 — MCL hierarchy drill-down

```sql
SELECT TOP (15)
  mcl1_text AS level1, mcl2_text AS level2, mcl3_text AS level3, mcl4_text AS level4,
  SUM(CAST(total_exc_vat_price AS float)) AS net_sales,
  SUM(CAST(total_quantity AS float))      AS qty,
  COUNT(DISTINCT item_code)               AS sku_count,
  COUNT(DISTINCT model_color)             AS model_color_count
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY mcl1_text, mcl2_text, mcl3_text, mcl4_text
ORDER BY net_sales DESC;
```

Counts here are exact `COUNT(DISTINCT ...)` on selling rows, not `APPROX_COUNT_DISTINCT`. State the
unit: SKU, รุ่น-สี, or ชิ้น.

---

## 6. Sales team, store, sqm

### QT-16 — top salesmen (OFFLINE)

**Fixed tool:** **none** (`top_salesmen_synapse` is fact-based, and it returns no qty/tickets).

```sql
SELECT TOP (10)
  salesman                       AS salesman,
  salesman_name                  AS salesman_name,
  sales_manager_name             AS sales_manager_name,
  SUM(CAST(total_exc_vat_price AS float)) AS net_sales,
  SUM(CAST(total_quantity AS float))      AS qty
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
  AND main_channel = 'OFFLINE'
  AND salesman_name IS NOT NULL
GROUP BY salesman, salesman_name, sales_manager_name
ORDER BY net_sales DESC;
```

Salesman is branch/area level, not a till operator.

### QT-17 — sales per square metre

```sql
SELECT TOP (5) branch_code, MAX(new_sqm) AS sqm,
  SUM(CAST(total_exc_vat_price AS float)) AS net_sales,
  SUM(CAST(total_exc_vat_price AS float)) / NULLIF(MAX(new_sqm), 0) AS net_sales_per_sqm
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
  AND main_channel = 'OFFLINE'
GROUP BY branch_code
HAVING MAX(new_sqm) > 0
ORDER BY net_sales_per_sqm DESC;
```

`new_sqm` repeats on every row of a branch, so it must be `MAX`-ed per branch, not summed. If a
50 m² threshold is used, say so; the snapshot has no built-in threshold.

---

## 7. Discount and margin

### QT-18 — discount% and margin% by category

```sql
SELECT
  ISNULL(category, 'Unknown') AS category,
  SUM(CAST(total_discount_amount AS float)) / NULLIF(SUM(CAST(price_sign AS float)), 0) * 100 AS discount_pct,
  CASE WHEN COUNT(cogs) = COUNT(*)
       THEN (SUM(CAST(total_exc_vat_price AS float)) - SUM(CAST(cogs AS float)))
            / NULLIF(SUM(CAST(total_exc_vat_price AS float)), 0) * 100
       ELSE NULL END AS margin_pct
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY ISNULL(category, 'Unknown')
ORDER BY discount_pct DESC;
```

For Nov 2026 the margin column is NULL for every row group — report
`[MISSING: cogs not populated 2026-11-01+]` once, not per category, and keep the discount table.

### QT-19 — sales-type performance

```sql
SELECT
  ISNULL(sales_type_desc, 'Unknown') AS sales_type_desc,
  SUM(CAST(total_exc_vat_price AS float)) AS net_sales,
  SUM(CAST(total_quantity AS float))      AS qty,
  SUM(CAST(total_exc_vat_price AS float)) / NULLIF(SUM(CAST(total_quantity AS float)), 0) AS asp,
  SUM(CAST(total_discount_amount AS float)) / NULLIF(SUM(CAST(price_sign AS float)), 0) * 100 AS discount_pct
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY ISNULL(sales_type_desc, 'Unknown')
ORDER BY net_sales DESC;
```

### QT-20 — member vs non-member (aggregate, approved scope)

```sql
SELECT ISNULL(member_type, 'Unknown') AS member_type,
  SUM(CAST(total_exc_vat_price AS float)) AS net_sales,
  SUM(CAST(total_quantity AS float))      AS qty,
  SUM(CASE WHEN member_count > utp_count AND utp_count > 0
           THEN utp_count ELSE member_count END) AS member_tickets
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY ISNULL(member_type, 'Unknown')
ORDER BY net_sales DESC;
```

Aggregate only — no per-person output, no code-to-name resolution. State that the scope is all
branches here and that CRM has a different branch scope and no COGS. The `member_count` guard is
needed because return rows carry a negative `utp_count`.

---

## 8. Target and stock — routed, no template

| Question | Why there is no template | Route |
|---|---|---|
| Target, achievement %, GP vs target | No target table in this plugin's data set; the target is branch-day only and incl-VAT | **mcg-target-agent** (`sales_target_vs_actual_synapse`) |
| Stock on hand, stock aging, stock movement | The snapshot has no stock columns | **mcg-inventory-agent** (`stock_on_hand_synapse`, `fact_MB52`) |
| PO / STO / receiving | Sales In, not Sales Out | **mcg-inventory-agent** (`po_summary_synapse`) |
| Member tier, RFM, frequency, member discount, return, invoice | The snapshot has aggregate member flags, not a CRM record | **mcg-crm-agent** (`poc_fact_sales_with_crm`) |

---

## 9. Counts

### QT-21 — exact counts

```sql
SELECT
  COUNT(DISTINCT item_code)    AS sku_count,
  COUNT(DISTINCT model_color)  AS model_color_count,
  COUNT(DISTINCT branch_code)  AS branch_count
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>';
```

Sales counts are period-filtered; master counts from `dim_article` are not. State the unit and the
filter. Do not use `APPROX_COUNT_DISTINCT` when the count is the answer.

---

## 10. Column map — what changed from the fact table

If a template, an older skill, or a draft names a fact-table column, this is the Sales Out
equivalent. "—" means the metric is not on the snapshot.

| Fact-table name | Snapshot name | Note |
|---|---|---|
| `Date_Key` | `sold_date` | Sales Out date |
| `Price_After_Discount_Exclude_VAT` | `total_exc_vat_price` | net sales, excl VAT |
| `Total_Quantity` | `total_quantity` | pieces |
| `Total_Discount_Exclude_VAT` | `total_discount_amount` | discount |
| `Total_COGS` | `cogs` | **NULL from 2026-11-01** |
| `Gross` | — | no column; gross = net − `cogs` |
| `Margin` | — | no column; margin = (net − `cogs`) / net |
| `Total_Ticket` | `utp_count` | ticket measure per TM 2026-12-23; real receipt count (327,044 in Nov 2026 vs Postgres 327,038) |
| `Article_Key` | `item_code` | SKU |
| `Branch_Code_Key` | `branch_code` | branch |
| `main_channel` | `main_channel` | same name |
| `salesman`, `salesman_name` | `salesman`, `salesman_name` | same |
| `Product` / `category` / `gender` | `product` / `category` / `gender` | same |
| `col_name`, `col_tone`, `design_text`, `theme_text` | same | snapshot carries them |
| `Stock_*` | — | no stock on the snapshot |
| `Article_Model` (dim) | `model` | per row on the snapshot |
| `Article_Model_Color` (dim) | `model_color` | per row on the snapshot |
| `Size` (dim) | `size` | per row |
| `Color` (dim) | `color`, `col_name` | per row |
| `Brand_Text` (dim) | `brand_name` | per row |
| `Level1…Level5_*_Text` (dim) | `mcl1_text` … `mcl5_text` | per row |
| `Sales_Type_Text` (dim) | `sales_type_desc` | per row |
| `Vendor_No` / `Vendor_Name` (dim) | `vendor_no` / `vendor_name` | per row |
| `Branch_SQM` (dim) | `new_sqm` | per row; `MAX` per branch, never `SUM` |
| `Regional_Text` (dim) | `regional_text` | **do not group by it** — mixed taxonomy; use `dim_branch` |
| `Changwat_Th` (dim) | `changwat_t` | province |

---

## 11. Templates that cannot be ported to the snapshot

| Metric | Why | Disposition |
|---|---|---|
| COGS / margin / gross profit for 2026-11-01 onward | `cogs` and `standard_cost_adj` are NULL 100% | `[MISSING: cogs not populated 2026-11-01+]`; a labelled comparison from the fact or Postgres is a different source, not a substitution |
| Stock on hand / stock aging | no stock columns | mcg-inventory-agent |
| Target / achievement | no target data | mcg-target-agent |
| Cost on the `standard_cost_adj` basis | NULL from 2026-11-01, and a different basis from `cogs` | report the basis and the gap, never substitute |
