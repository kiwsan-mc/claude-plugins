# Data context — the 10 allowlisted `ai` tables

What each allowlisted table is, who owns it, what grain it has, how fresh it is, what it may be
used for, and where its boundary is. Read this before choosing a table.

**Sources of truth**

| Fact | Source | Label |
|---|---|---|
| Table and column inventory (10 tables, 728 columns) | `reports/data/87-synapse-allowlist-columns.md` §2–3 | verified 2026-12-03T10:43:56Z |
| Snapshot cost-column state (Nov 2026) | `reports/data/88-snapshot-cost-columns.md` | verified 2026-12-03, window Nov 2026 |
| Postgres ↔ Synapse value proof | `reports/data/85-sales-postgres-vs-synapse-value-proof.md` | verified 2026-12-02, window Nov 2026 |
| Fact freshness / population | `reports/data/86-fact-freshness-check.md` | verified 2026-12-03 |
| Schema parity | `reports/data/61-sales-schema-postgres-vs-synapse.md`, `reports/architecture/64-sales-schema-parity-target-spec.md` | verified 2026-11-30 |
| Tool SQL and table use | `ai-gateway/container-apps/mcp-toolbox/tools.yaml`, toolset `retail_sales_synapse_tools` | as deployed in that file |

**The one rule that outranks the rest**

> **Sales Out = `ai.daily_sales_snapshot`** (TM, 2026-12-03). It is the only Sales Out source for
> this plugin, and it is reached by **raw `sales_agent_synapse` SQL only**.
>
> **`ai.fact_sales_and_stock_daily` is not Sales Out.** It is a separate population (sales rows and
> stock rows in one table) and it is what every fixed measure tool reads. Never present a fact
> figure as Sales Out, never sum the two, never join them 1:1.

The snapshot is a Postgres-shaped mirror of the retired Postgres table: 132 columns, sales rows
only, `MAX(sold_date)` = **2026-12-01** (measured 2026-12-03). Its revenue and quantity reconcile to
Postgres to 0.0002%; its cost columns are broken from 2026-11-01 (report 88).

---

## 1. Domain map

| Table | Domain | Owner agent | Role for this plugin |
|---|---|---|---|
| `ai.daily_sales_snapshot` | **Sales Out** | **mcg-sales-out-agent** (sales) | **The Sales Out table.** All KPI, channel, product, salesman, YoY questions — raw SQL |
| `ai.fact_sales_and_stock_daily` | Sales + stock fact (separate population) | shared: mcg-sales-out-agent (comparison) · mcg-inventory-agent (stock) | **Not Sales Out.** Source behind every fixed measure tool; usable only as a labelled comparison / cost source |
| `ai.dim_article` | Product master | mcg-product-agent (shared: 5 toolsets) | Join for model, model-colour, size, colour, brand, MCL, vendor; master counts |
| `ai.dim_branch` | Branch master | shared: sales, inventory, target, crm | Join for channel, region, province, cluster, sqm, salesman |
| `ai.fact_MB52` | Current on-hand stock | mcg-inventory-agent | Stock — **not Sales Out** |
| `ai.fact_stock_month_ending` | Month-end stock | mcg-inventory-agent | Stock — **not Sales Out** |
| `ai.fact_po_sto` | Purchase orders + stock transfer orders | mcg-inventory-agent | Sales In — **not Sales Out** |
| `ai.fact_daily_sales_account` | Company/invoice sales | mcg-target-agent | A different sales population — **not Sales Out** |
| `ai.dim_target_main_lines` | Branch-level daily target | mcg-target-agent | Target — absent from this plugin |
| `ai.poc_fact_sales_with_crm` | Member/CRM sales | mcg-crm-agent | Deep member/CRM work; invoice key |

Column-level detail: `columns/<table>.md` (one file per table, generated from report 87).

---

## 2. Table by table

### 2.1 `ai.daily_sales_snapshot` — Sales Out

| Item | Value | Label |
|---|---|---|
| Columns | **132** (`columns/daily_sales_snapshot.md`) | verified (87) |
| Grain | no declared key; **not unique** at (`sold_date`, `item_code`, `branch_code`) — 439,919 rows on 421,548 keys in Nov 2026 | verified (88) |
| Freshness | `MAX(sold_date)` = **2026-12-01**; `MIN` = 2024-07-01 | verified 2026-12-03 (86 S2/S6) |
| Row type | **sales only** — no stock-only rows, no selling-row filter | verified (88; 86) |
| Revenue / quantity | reconcile to Postgres: −836.45 THB (0.0002%) and −1 unit, Nov 2026 | verified (88, 85) |
| `utp_count` | ticket measure (TM 2026-12-23) — populated; 327,044 receipts in Nov 2026 vs Postgres 327,038 | verified 2026-12-23 |
| `cogs` | **NULL 100% for Nov 2026** (0 of 439,919); last populated 2026-10-31, first NULL with sales 2026-11-01 | verified (88) |
| `standard_cost_adj` | **NULL 100% for Nov 2026**; same cutoff | verified (88) |
| `margin` / `gross` columns | **do not exist** | verified (88) |
| Currency / VAT | THB; `total_exc_vat_price` excludes VAT | verified (88) |

**Metric semantics.**

| Measure | Definition |
|---|---|
| Net sales | `SUM(total_exc_vat_price)` |
| Quantity | `SUM(total_quantity)` |
| Receipts | `SUM(utp_count)` → ATV = net / tickets; UPT = qty / tickets |
| Discount | `SUM(total_discount_amount)`; list-price denominator `SUM(price_sign)` |
| Gross profit | `total_exc_vat_price − cogs` — **only where `cogs` is populated** |
| Margin | `(total_exc_vat_price − cogs) / total_exc_vat_price` |
| Cost (alternative basis) | `standard_cost_adj` — **not interchangeable with `cogs`** (24.97% vs 36.58% of revenue, Postgres Nov) |

**The cost cutoff is the decisive caveat.** For 2026-11-01 onward, `cogs` and `standard_cost_adj`
are NULL. A margin computed from them is NULL, not zero. The answer is
`[MISSING: cogs not populated 2026-11-01+]`. Do not substitute the fact table, do not report 0, do
not report 100%, and do not use `Gross` (the snapshot has no such column).

**Allowed use.** Every Sales Out question: net sales, quantity, receipts, ATV/UPT, discount,
channel, region, product, model/model-colour, size, colour, salesman, store, sqm, YoY, daily trend,
member vs non-member aggregate. Margin/COGS only up to 2026-10-31.

**Boundary.** It carries person-name columns and is Restricted under AIW-APR-015: aggregate output
only, no individual/row-level output, no code-to-name resolution. The k-anonymity threshold is not
set, so keep member/regional output coarse and state the aggregation.

### 2.2 `ai.fact_sales_and_stock_daily` — not Sales Out

| Item | Value | Label |
|---|---|---|
| Columns | **56** (`columns/fact_sales_and_stock_daily.md`) | verified (87) |
| Grain | one row per `Date_Key` × `Article_Key` × `Branch_Code_Key` (unique on 2026-11-30) | verified (86 S10) |
| Freshness | `MAX(Date_Key)` = **2026-12-02**; `MIN` = 2024-08-01 | verified 2026-12-03 (86 S1) |
| Row population | selling rows are **1.06%** of rows; 98.66% stock-only, 0.88% both | verified (86 S4/S11) |
| Cost | `Total_COGS`, `Gross`, `Margin` — all complete on selling rows | verified (86) |

**It is not Sales Out.** It differs from the snapshot in population (stock rows), in column shape
(56 vs 132), in grain, and in freshness (+1 day). It is the source every fixed measure tool reads,
which is exactly why those tools cannot answer a Sales Out question.

**Allowed use here.** Two things only, both labelled:
1. a **cost/margin comparison** where the snapshot's cost is NULL, stated as a different source and
   a different cost basis;
2. a **separate stock aggregate**, if the inventory agent is not the better route.

Never a Sales Out number. Never summed with the snapshot.

### 2.3 `ai.dim_article` — product master

| Item | Value | Label |
|---|---|---|
| Columns | **66** (`columns/dim_article.md`) | verified (87) |
| Allowlisted by | sales, inventory, target, product, crm (5 toolsets) | verified (87 §3.1) |
| Key | `Article_Key` (nvarchar 100) — join to `snapshot.item_code` | declared join key; one-row-per-key not measured here |
| Freshness | no date column in the 66 | `[MISSING: dimension refresh date]` (87) |
| What it carries | model (`Article_Model`), model-colour (`Article_Model_Color`), `Color`, `Color_Name`, `Size`, `Size_Running`, brand, Level1–5 hierarchy, gender, season, aging zone, sales type, price, cost, vendor | verified (87) |

**Allowed use.** Product attributes and master counts: "จำนวนรุ่น" = `Article_Model_Color`, SKU =
`Article_Key`, size, colour, brand, hierarchy, vendor. `Color_Tone` is unpopulated (100% NULL).

**Boundary.** Owned by mcg-product-agent. A master count is not a sales count; a sold count is
period-filtered on the snapshot.

### 2.4 `ai.dim_branch` — branch master

| Item | Value | Label |
|---|---|---|
| Columns | **143** (`columns/dim_branch.md`) | verified (87) |
| Allowlisted by | sales, inventory, target, crm (4 toolsets) | verified (87 §3.1) |
| Key | `Branch_Code_Key` — join to `snapshot.branch_code` | declared join key; uniqueness not measured here |
| Freshness | `Updated_Date`, `ETL_Date`, `Modify_Date`, `AI_ETL_Date` | verified (87); no measured max date |
| Holds | stores **and** customers — filter `Source_File_Code = 'S'` for physical stores | verified (tools.yaml) |
| Channel | `Main_Channel` = OFFLINE/ONLINE; `Main_Channel_Text` is a store-type taxonomy | verified (tools.yaml) |
| Region | `Regional_Text` (dynamic label set) | verified (tools.yaml) |
| Area | `Branch_SQM` is **already square metres**; `Branch_SQCM` is the sq-cm twin | verified (tools.yaml) |

**Allowed use.** Region, province/district, cluster, space range, store area, store name,
salesman/manager names. Region labels are dynamic and source-specific: never compare a name across
sources, and reconcile region rows against the company total.

**Boundary.** Shared dimension. Inventory, target and CRM read the same rows with different filters.

### 2.5 `ai.fact_MB52` — current on-hand stock

| Item | Value | Label |
|---|---|---|
| Columns | **56** (`columns/fact_MB52.md`) | verified (87) |
| Allowlisted by | inventory only | verified (87 §3.1) |
| Grain | one snapshot date only ("current on-hand") | verified (tools.yaml) |
| Key measures | `Stock_Total_Quantity` (total basis), `Stock_Quantity` / `Stock_Amount` / `Stock_Amount_Standard` (balance basis), `Stock_Total_Selling_Price` | verified (tools.yaml) |
| Identity | `Stock_Total_Quantity = Stock_Quantity + Intransit_Quantity + Blocked_Quantity` | verified 2026-09-22 in the tool description |

**Not Sales Out.** Inventory domain. The business "สต็อกคงเหลือ" figure is the **balance** basis;
`Stock_Total_*` is the total basis and runs ~1.84% higher. Label the basis.

### 2.6 `ai.fact_stock_month_ending` — month-end stock

| Item | Value | Label |
|---|---|---|
| Columns | **57** (`columns/fact_stock_month_ending.md`) | verified (87) |
| Allowlisted by | inventory only | verified (87 §3.1) |
| Date | `Stock_EOM_Date` — **always filter it** | verified (tools.yaml) |
| Measures | `Stock_Total_*` and the balance family, plus grade/status | verified (87) |

**Not Sales Out.** Inventory domain.

### 2.7 `ai.fact_po_sto` — purchase orders + stock transfer orders

| Item | Value | Label |
|---|---|---|
| Columns | **91** (`columns/fact_po_sto.md`) | verified (87) |
| Allowlisted by | inventory only | verified (87 §3.1) |
| Date | `Date_Key` | verified (87) |
| What it carries | PO header/line, vendor, PO quantity/value, GR quantity/value, delivery and expected dates, STO fields, fabric attributes | verified (87) |

**Not Sales Out.** This is **Sales In**. Route receiving/order questions to mcg-inventory-agent.
Never add PO value to Sales Out.

### 2.8 `ai.fact_daily_sales_account` — company/invoice sales

| Item | Value | Label |
|---|---|---|
| Columns | **51** (`columns/fact_daily_sales_account.md`) | verified (87) |
| Allowlisted by | target only (`sales_query_synapse`) | verified (87 §3.1) |
| Grain | invoice-level | verified (tools.yaml) |
| Date | `Date_Key` | verified (87) |
| Measures | `Quantity`, `COGS`, `Discount`, `Net_Sales_BGP`, `GP`, `Rebate`, `Net_Sales_After_Rebate_Calculate`, `Margin` | verified (87) |
| Population | includes SI billing types Z210/Z220, **omits** Z250/Z260/Z860/ZC26/ZC83/ZC84 | verified (tools.yaml) |

**Not Sales Out.** Different population, grain and cost convention (`Net_Sales_BGP − COGS`).
Never add or compare without labelling both.

⚠️ The `sales_query_synapse` description says to filter `Tax_Invoice_Date`, but **that column is not
in the table's 51 catalogued columns**; the date column that exists is `Date_Key`.
`[MISSING: confirmation of the intended date column]`.

### 2.9 `ai.dim_target_main_lines` — branch-level daily target

| Item | Value | Label |
|---|---|---|
| Columns | **5** (`columns/dim_target_main_lines.md`) | verified (87) |
| Allowlisted by | target only | verified (87 §3.1) |
| Content | `Target_Year`, `Target_Month`, `Branch_Code`, `Target_Date`, `Target_exc_vat` | verified (87) |
| Granularity | branch × day only — no category, channel, cluster, LY | verified (tools.yaml) |
| VAT | target tools compare it against an incl-VAT actual | verified (tools.yaml) |

**Not in this plugin's data set.** Every target/achievement question routes to mcg-target-agent.

### 2.10 `ai.poc_fact_sales_with_crm` — member/CRM sales

| Item | Value | Label |
|---|---|---|
| Columns | **71** (`columns/poc_fact_sales_with_crm.md`) | verified (87) |
| Allowlisted by | crm only (`member_sales_agent_synapse`) | verified (87 §3.1) |
| Grain | sales line with customer/CRM attributes | verified (tools.yaml) |
| History | starts **2026-09-19** → no full prior year, so no YoY yet | verified (tools.yaml) |
| Cost | **no COGS column** → no margin | verified (tools.yaml) |
| Keys | invoice (`Sales_Order_No`) and member (`Customer_Code`) | verified (tools.yaml) |
| Scope | all sales; rows with no `Customer_Code` are non-member | verified (tools.yaml) |

**Not this plugin's tool surface.** Deep member work — tier, RFM, frequency, member discount,
returns — routes to mcg-crm-agent. The snapshot can produce an **aggregate** member vs non-member
split (`member_type`, `member_count`) within the approved scope; CRM produces the per-person view.

⚠️ `poc_fact_sales_with_crm_backup20261028_beforechangelogic` is out of scope and must never be
queried as a reporting source (report 87 §5).

---

## 3. The "do not combine" rule

| Never | Why |
|---|---|
| Sum or compare `daily_sales_snapshot` with `fact_sales_and_stock_daily` | Different population (the fact mixes stock rows), different shape, different grain, one day apart |
| Use a fixed measure tool's number as Sales Out | Every fixed measure tool reads the fact, not the snapshot |
| Dedupe the snapshot by (`sold_date`, `item_code`, `branch_code`) | 439,919 rows sit on 421,548 keys. The repeated rows are real (different price/quantity/cause). `DISTINCT` drops revenue |
| Join the snapshot 1:1 to any other table | The key is not unique; a 1:1 join either fans out or silently drops rows |
| Add `fact_daily_sales_account` (invoice) to Sales Out | Different billing-type population and grain |
| Add `fact_po_sto` value to any sales figure | Sales In vs Sales Out |
| Treat `poc_fact_sales_with_crm` net sales as company Sales Out | Different scope; no COGS; starts 2026-09-19 |
| Use the snapshot's per-row `regional_text` as the region grouping | Old and new taxonomies are mixed per row → an apparent large drop that is a regrouping |
| Substitute `standard_cost_adj` for `cogs` | Different bases: 24.97% vs 36.58% of revenue (Postgres Nov 2026) |

**When two sources must appear in one answer**, keep them as separate labelled sections, state each
source in business language, and never produce a single blended total.

---

## 4. Cross-source caveats carried into every answer

1. **Freshness 2026-12-01.** Snapshot `MAX(sold_date)` = 2026-12-01 (measured 2026-12-03). The
   newest day is provisional; say "ณ วันที่ …", not "ครบทั้งวัน". The fact's anchor is 2026-12-02 —
   do not use it for a Sales Out date.
2. **Cost cutoff 2026-11-01.** `cogs` and `standard_cost_adj` are NULL 100% from 2026-11-01
   (populated through 2026-10-31). Margin/gross-profit for Nov 2026+ is
   `[MISSING: cogs not populated 2026-11-01+]`. This is a pipeline break, not an empty column — the
   whole table has 13,931,825 non-null `cogs` rows.
3. **No `margin` / `gross` columns.** Gross profit = `total_exc_vat_price − cogs`; margin =
   gross / `total_exc_vat_price`. `Gross` exists on the fact and in CRM, not here.
4. **Two cost bases, not interchangeable.** `cogs` (36.58% of Postgres Nov revenue) and
   `standard_cost_adj` (24.97%) differ by 11.6 pp on the same revenue. Never swap, average or add
   them.
5. **Row multiplicity.** Neither the snapshot nor Postgres is unique at
   (`sold_date`, `item_code`, `branch_code`). Do not dedupe and do not join 1:1. Sum every row.
6. **Float precision.** Snapshot money/quantity columns are `float`; report rounded, and make no
   cent-level reconciliation claim.
7. **Revenue/quantity agree with Postgres** to 0.0002% / 1 unit in Nov 2026; the ticket measure
   `utp_count` is 327,044 vs Postgres 327,038 (+6) and differs on 1,779/93,611 rows in 2026-11-01..07
   (+2). Row counts differ because of multiplicity, not lost facts.
8. **Region labels.** Dynamic, source-specific, mixed per row on the snapshot. Group from
   `dim_branch.Regional_Text`; reconcile region rows against the company total.
9. **Member.** Aggregate member vs non-member is allowed from the snapshot within AIW-APR-015; the
   per-person view and invoice-level work are CRM. The two have different branch scopes.
10. **Target.** Branch-day only, incl-VAT denominator, absent from this plugin. Route every target
    question.
11. **Restricted object.** `daily_sales_snapshot` carries person names. Aggregate output only.

---

## 5. Which table for which question

| Question | Use | Route if not here |
|---|---|---|
| Sales, revenue, net sales, quantity, receipts, ATV/UPT | snapshot | — |
| Discount %, channel, region, province, cluster | snapshot (+ `dim_branch` for region/sqm) | — |
| Product, model, model-colour, size, colour, brand, hierarchy, vendor | snapshot columns + `dim_article` when the master is needed | — |
| Salesman / manager | snapshot `salesman`, `salesman_name` | — |
| Store area, sales per sqm | snapshot + `dim_branch.Branch_SQM` | — |
| YoY | snapshot, same number of days | — |
| COGS / margin / gross profit, **up to 2026-10-31** | snapshot `cogs` | — |
| COGS / margin / gross profit, **2026-11-01 onward** | `[MISSING]` | labelled comparison from the fact or Postgres; **not a substitution** |
| Member vs non-member aggregate | snapshot `member_type` / `member_count` | — |
| Member tier, RFM, frequency, member discount, return, invoice | — | mcg-crm-agent (`poc_fact_sales_with_crm`) |
| Target, achievement %, GP vs target | — | mcg-target-agent |
| Stock on hand, stock aging, stock movement, PO/STO | — | mcg-inventory-agent |
| Product master counts, assortment | `dim_article` | mcg-product-agent for master-only questions |
