# Synapse SQL usage — Sales Out on `ai.daily_sales_snapshot`

How to call the Sales Out tools and write T-SQL against the snapshot. TM decision B (2026-12-04)
keeps Sales Out on **`ai.daily_sales_snapshot`**; this file does not reopen the table choice and does
not introduce `ai.fact_sales_and_stock_daily` as a Sales Out source.

Companion files: `query-templates.md` (ready-made queries), `data-context.md` (table boundaries and
grain), `columns/daily_sales_snapshot.md` (the 132-column dictionary), `tool-name-map.md` (the
old→new tool history).

---

## 1. Tool names — old → current

| Old (retired) | Current | Note |
|---|---|---|
| `max_sold_date` | **no tool** — raw `SELECT MAX(sold_date) FROM ai.daily_sales_snapshot` | The name is gone. The current `max_sold_date_synapse` is **not** a substitute: it reads the fact table (2026-12-02 measured; the dashboard shows 4 Dec) rather than the snapshot (2026-12-01). |
| `sales_agent` | `sales_agent_synapse` | The raw T-SQL tool. This is the only Sales Out query path. |
| `pg_describe_table` | `retail_sales_schema_cheatsheet_synapse` (once per conversation) / `search_columns_synapse` (one column) | The Postgres describe tool no longer exists. |
| `pg_list_tables` | `retail_sales_schema_cheatsheet_synapse` / `search_columns_synapse` | The cheatsheet lists the four queryable objects and their columns. |
| `pg_search_columns` | `search_columns_synapse(schema='ai', pattern='%…%')` | Filter on `schema`, not on a table name. |
| server alias `mcg-toolbox-pg` | server alias `mcg-sales-out-agent` | Full prefix: `mcp__plugin_mcg-sales-out-agent_mcg-sales-out-agent__` |

**Why the old names fail.** They resolve to nothing on `mcg-sales-out-agent`. A call returns an
error, and a model that does not notice may invent the result. Never write an old name in a prompt,
a template, or prose that a model could copy.

**Do not use `describe_table_synapse` either.** It exists but its statement fails on its own string
assembly and returns nothing (A08 report 12, F-01). Use the cheatsheet or `search_columns_synapse`.

---

## 2. The snapshot table and its columns

`ai.daily_sales_snapshot` is a BASE TABLE in schema `ai` on Synapse: 132 columns, **sales rows
only**, **no `id` column**. It is not `ai.fact_sales_and_stock_daily` (different object, different
population, different freshness).

| Column | Type | Meaning |
|---|---|---|
| `sold_date` | date | Sale date. The only filter column for a date range. |
| `total_exc_vat_price` | float | Net sales, excluding VAT (THB). |
| `total_quantity` | float | Units sold — จำนวนชิ้น. |
| `total_discount_amount` | float | Discount amount. |
| `utp_count` | float | Ticket measure — จำนวนใบเสร็จ (TM 2026-12-23). Populated on this table. |
| `ticket_count` | float | Exists and is populated, but **not** the ticket measure: use `utp_count` per TM 2026-12-23. Differs on 1,779/93,611 rows in 2026-11-01..07 (+2). |
| `cogs` | float | Cost of goods sold. NULL from 2026-11-01. |
| `standard_cost_adj` | float | Adjusted standard cost. A different basis from `cogs`; also NULL from 2026-11-01. |
| `item_code` | varchar | SKU. |
| `branch_code` | varchar | Branch code. |
| `fy_year` | bigint | Fiscal year as a 4-digit number (`2027`), unquoted. |

**These fact-table names are not this table.** `Date_Key`, `Price_After_Discount_Exclude_VAT`,
`Total_Quantity`, `Total_COGS`, and `Total_Discount_Exclude_VAT` belong to
`ai.fact_sales_and_stock_daily`. The snapshot equivalents are `sold_date`,
`total_exc_vat_price`, `total_quantity`, and `cogs`. Do not mix the two sets in one query, and do
not rename one to look like the other.

Column-name casing matters. The names above are exactly as the catalogue returns them. If a name is
not in `columns/daily_sales_snapshot.md`, `retail_sales_schema_cheatsheet_synapse`, or the result of
`search_columns_synapse`, do not use it.

---

## 3. T-SQL rules

The endpoint is T-SQL, not Postgres. The four dialect slips below are the ones that produced the
dashboard errors.

| Wrong (other dialect) | Correct (T-SQL) |
|---|---|
| `EXTRACT(YEAR FROM sold_date)` / `EXTRACT(MONTH FROM sold_date)` | `DATEPART(YEAR, sold_date)` / `DATEPART(MONTH, sold_date)` |
| `LIMIT 10` | `SELECT TOP (10) …` |
| `price::float` | `CAST(price AS float)` |
| `DATE_TRUNC('month', sold_date)` | `DATEFROMPARTS(YEAR(sold_date), MONTH(sold_date), 1)`; use `EOMONTH(sold_date)` for month end |

Also:

- Filter `sold_date` directly (`WHERE sold_date BETWEEN …`). Never wrap the column in a function in
  `WHERE`; that defeats the range scan.
- `fy_year` is bigint: write `fy_year = 2027`, not `'FY27'` and not `27`.
- No CTE (`WITH … AS`) in this skill's ad-hoc queries. Use conditional `SUM(CASE WHEN … THEN … END)`.
- Divide only after `SUM`, and cast both sides: `SUM(CAST(a AS float)) / NULLIF(SUM(CAST(b AS float)), 0)`.
- Percentages: multiply by `100` explicitly. T-SQL has no `PERCENT` suffix.

---

## 4. Corrected SQL examples

Placeholders in angle brackets come from the anchor query (`SELECT MAX(sold_date)` plus the FY
derivation in `query-templates.md` QT-01). Never type a date from memory.

### 4.1 Monthly totals

```sql
SELECT
  DATEPART(YEAR, sold_date)  AS sales_year,
  DATEPART(MONTH, sold_date) AS sales_month,
  SUM(CAST(total_exc_vat_price AS float))   AS net_sales,
  SUM(CAST(total_quantity AS float))        AS qty,
  SUM(CAST(utp_count AS float))             AS tickets
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY DATEPART(YEAR, sold_date), DATEPART(MONTH, sold_date)
ORDER BY sales_year, sales_month;
```

For a multi-FY trend, set `<start>` to the earliest FY start and `<end>` to `max_date`.

### 4.2 Year-on-year, no CTE

```sql
SELECT
  DATEPART(MONTH, sold_date) AS sales_month,
  SUM(CASE WHEN sold_date BETWEEN '<fy_curr_start>' AND '<max_date>'
           THEN CAST(total_exc_vat_price AS float) ELSE 0 END) AS net_sales_curr,
  SUM(CASE WHEN sold_date BETWEEN '<fy_prev_start>' AND '<same_day_prev>'
           THEN CAST(total_exc_vat_price AS float) ELSE 0 END) AS net_sales_prev
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<fy_prev_start>' AND '<max_date>'
GROUP BY DATEPART(MONTH, sold_date)
ORDER BY sales_month;
```

`same_day_prev` is exactly one year before `max_date` (Apple-to-Apple). Compute growth in the
answer: `(curr − prev) / NULLIF(prev, 0) * 100`. Do not add a second query just for the ratio.

### 4.3 Top brand (and top category)

```sql
SELECT TOP (10)
  ISNULL(brand_name, 'Unknown') AS brand_name,
  SUM(CAST(total_exc_vat_price AS float)) AS net_sales,
  SUM(CAST(total_quantity AS float))      AS qty
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY ISNULL(brand_name, 'Unknown')
ORDER BY net_sales DESC;
```

For category, `product`, or รุ่น-สี, keep the same shape and swap `brand_name` for `category`,
`product`, or `model_color`. One dimension per query; do not put two dimensions in one `GROUP BY`.

**Dimension-key caveat.** The snapshot already carries `brand_name`, `category`, `product`,
`mcl1_text`–`mcl5_text`, `size`, `color`, `col_name`, and `col_tone`, so a top-brand or top-category
question needs no dimension join. If a name is genuinely absent and `dim_article` is required, the
join key would be `item_code` → `Article_Key`; that mapping is **`[MISSING]`** — it has not been
verified. **Do not assume it.** Confirm it first (distinct counts plus a sample of matched rows) and
state the confirmation before writing the join. Until then, answer from snapshot columns and use
`dim_product_list_synapse` only to inspect the master, not to join. `dim_branch` is joined on
`Branch_Code_Key = branch_code` in QT-09; verify row counts there too, and never let a dimension join
multiply snapshot rows.

---

## 5. Anti-patterns — wrong, will fail

Each item below is **wrong** and is written inline so it is not mistaken for a template.

| Anti-pattern | What happens |
|---|---|
| `EXTRACT(YEAR FROM Date_Key)` | Parse error — T-SQL has no `EXTRACT`. `Date_Key` is also a fact-table column, not the snapshot's `sold_date`. |
| `LIMIT 10` | Parse error — T-SQL uses `SELECT TOP (10)`, not `LIMIT`. |
| `FROM ai.fact_sales_and_stock_daily` in a Sales Out query | Wrong table. Different population (sales and stock rows), different freshness, and not Sales Out. |
| `Date_Key` in a Sales Out query | Wrong column. The snapshot date is `sold_date`. |
| `Price_After_Discount_Exclude_VAT` in a Sales Out query | Wrong column. The snapshot measure is `total_exc_vat_price`. |
| `mcg_aiplatform_sales` | Retired Postgres table. It is not on `mcg-sales-out-agent` and the old server is frozen. |
| `max_sold_date` | Retired tool name. Use the raw `MAX(sold_date)` query. |
| `pg_describe_table` | Retired tool name. Use the cheatsheet or `search_columns_synapse`. |
| `price::float` | Postgres cast syntax. T-SQL uses `CAST(price AS float)`. |
| `DATE_TRUNC('month', sold_date)` | No such T-SQL function. Use `DATEFROMPARTS` / `EOMONTH`. |

A Sales Out query that contains any row above is rejected before execution or returns a number from
the wrong table. Neither is acceptable in an answer.

---

## 6. Snapshot-specific facts

### 6.1 `utp_count` is the ticket measure

`utp_count` is a real column on this table (`float`, populated) and is the ticket measure per TM
2026-12-23. November 2026 sums to **327,044** receipts (Postgres: 327,038). `ticket_count` also exists
and is populated, but is not the ticket measure: use `utp_count` for Sales Out tickets. They differ on
1,779/93,611 rows in 2026-11-01..07 (+2; 58,967 vs 58,969), and `ticket_count` matches Postgres's
ticket count (327,038 in Nov 2026). The dashboard's "no `ticket_count`" note describes the **fact
table**, which has no receipt key; it does not describe the snapshot. Ticket, ATV, and UPT are
answerable from the snapshot.

### 6.2 Cost, gross profit, margin

`cogs` and `standard_cost_adj` are **NULL 100% from 2026-11-01** (populated through 2026-10-31).
The snapshot has no `gross` or `margin` column. Derive them only when every row in scope carries a
cost:

```sql
SELECT
  SUM(CAST(total_exc_vat_price AS float)) AS net_sales,
  SUM(CAST(cogs AS float))                AS cogs_total,
  COUNT(cogs)                             AS cogs_rows,
  COUNT(*)                                AS all_rows,
  CASE WHEN COUNT(cogs) = COUNT(*)
       THEN SUM(CAST(total_exc_vat_price AS float)) - SUM(CAST(cogs AS float))
       ELSE NULL END AS gross_profit,
  CASE WHEN COUNT(cogs) = COUNT(*)
       THEN (SUM(CAST(total_exc_vat_price AS float)) - SUM(CAST(cogs AS float)))
            / NULLIF(SUM(CAST(total_exc_vat_price AS float)), 0) * 100
       ELSE NULL END AS margin_pct
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>';
```

- `COUNT(cogs) = COUNT(*)` → `gross = total_exc_vat_price − cogs` and
  `margin = gross / total_exc_vat_price` are usable.
- `COUNT(cogs) = 0` → **`[MISSING: cogs not populated 2026-11-01+]`**. Do not report 0, do not
  report 100%, and do not substitute the fact table's `Total_COGS`.
- Partial coverage → report the coverage and do not present the margin as complete.

`standard_cost_adj` is a **different cost basis** from `cogs` (24.97% vs 36.58% of November revenue
on Postgres). Never swap them, average them, or add them.

### 6.3 Freshness

`MAX(sold_date)` on the snapshot is **2026-12-01** (measured 2026-12-03). The dashboard's 4 Dec is
a fact-table date, not the snapshot's max. They are different sources; do not use one as the anchor
for the other.

### 6.4 Row multiplicity

The table is **not unique** at (`sold_date`, `item_code`, `branch_code`): November 2026 has
**439,919 rows on 421,548 keys**. The repeated rows are real sale rows (different price, quantity, or
reason). Do not `SELECT DISTINCT` or `GROUP BY` the key to "clean" them, and do not join 1:1 to
another table. Every total is `SUM` over all rows.

### 6.5 No `id`

There is no `id` column. Use the business keys (`sold_date`, `item_code`, `branch_code`) for
grouping and filters, and remember that even that triple is not unique.

---

## 7. Dashboard note

The screenshot's figures and labels are fact-table output, not Sales Out. That covers the 4 Dec
freshness, the 1.756B vs 1.810B comparison, the "no `ticket_count`" note, the region labels, the
branch code+name column, and the model code. The snapshot has different freshness and different
columns, so those values cannot be carried over.

> ⚠️ **Dashboard:** the screenshot's 4 Dec freshness, 1.756B vs 1.810B, "no ticket_count", region labels, branch code+name and model code are `ai.fact_sales_and_stock_daily` figures, not the Sales Out snapshot; if the dashboard switches to `ai.daily_sales_snapshot`, re-run it and do not carry those fact numbers or labels over.

If the dashboard is moved to the snapshot, re-run every panel against `ai.daily_sales_snapshot`,
read the live `MAX(sold_date)` and column values in that run, and re-label the source. Do not reuse
a fact number, a fact date, or a fact label to fill a snapshot panel that has not been re-run.
