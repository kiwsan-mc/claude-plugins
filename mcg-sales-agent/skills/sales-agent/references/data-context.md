# Data context — the 10 allowlisted `ai` tables

What each allowlisted table is, who owns it, what grain it has, how fresh it is, what it may be
used for, and where its boundary is. Read this before choosing a table.

**Sources of truth**

| Fact | Source | Label |
|---|---|---|
| Table and column inventory (10 tables, 728 columns) | `reports/data/87-synapse-allowlist-columns.md` §2–3 | verified 2026-12-03T10:43:56Z |
| Fact freshness, population, semantics | `reports/data/86-fact-freshness-check.md` | verified 2026-12-03, read window Sep–Dec 2026 |
| Postgres ↔ Synapse value proof | `reports/data/85-sales-postgres-vs-synapse-value-proof.md` | verified 2026-12-02, window Nov 2026 |
| Schema parity | `reports/data/61-sales-schema-postgres-vs-synapse.md`, `reports/architecture/64-sales-schema-parity-target-spec.md` | verified 2026-11-30 |
| Tool SQL and table use | `ai-gateway/container-apps/mcp-toolbox/tools.yaml`, toolset `retail_sales_synapse_tools` | as deployed in that file |

**The one rule that outranks the rest**

> **Sales Out = `ai.fact_sales_and_stock_daily`.** It is the only Sales Out source for this plugin.
> `ai.daily_sales_snapshot` is **not** Sales Out. It is a Postgres-shaped mirror of the retired
> Postgres table, kept read-only under a restricted approval. Never present a snapshot figure as
> Sales Out, never sum the two, never reconcile one against the other inside one answer.

The TM confirmed this on 2026-12-03. The reason is measurable, not stylistic: the fact table is one
day fresher, and the snapshot's `cogs` column is 100% NULL for November 2026, so the snapshot cannot
supply cost or margin at all on that basis (report 86).

---

## 1. Domain map

| Table | Domain | Owner agent | Role for this plugin |
|---|---|---|---|
| `ai.fact_sales_and_stock_daily` | Sales Out + daily stock | **mcg-sales-agent** (sales) · shared with mcg-inventory-agent (stock) | **The Sales Out fact.** All KPI, channel, product, salesman, YoY questions |
| `ai.daily_sales_snapshot` | Retired Postgres mirror | Restricted — not a reporting source | **Not Sales Out.** Do not query for answers |
| `ai.dim_article` | Product master | mcg-product-agent (shared: 5 toolsets) | Join for model, model-colour, size, colour, brand, MCL hierarchy, vendor |
| `ai.dim_branch` | Branch master | Shared: sales, inventory, target, crm | Join for channel, region, province, cluster, sqm, salesman |
| `ai.fact_MB52` | Current on-hand stock | mcg-inventory-agent | Stock — **not** Sales Out |
| `ai.fact_stock_month_ending` | Month-end stock | mcg-inventory-agent | Stock — **not** Sales Out |
| `ai.fact_po_sto` | Purchase orders + stock transfer orders | mcg-inventory-agent | Sales In — **not** Sales Out |
| `ai.fact_daily_sales_account` | Company/invoice sales | mcg-target-agent | A different sales population — **not** Sales Out |
| `ai.dim_target_main_lines` | Branch-level daily target | mcg-target-agent | Target — absent from this plugin |
| `ai.poc_fact_sales_with_crm` | Member/CRM sales | mcg-crm-agent | Member split, invoice/ticket key — **not** Sales Out |

Column-level detail: `columns/<table>.md` (one file per table, generated from report 87).

---

## 2. Table by table

### 2.1 `ai.fact_sales_and_stock_daily` — the Sales Out fact

| Item | Value | Label |
|---|---|---|
| Columns | **56** (`columns/fact_sales_and_stock_daily.md`) | verified (87) |
| Grain | one row per `Date_Key` × `Article_Key` × `Branch_Code_Key` | verified for 2026-11-30 (86 S10: 1,353,991 keys, every key exactly 1 row) |
| Freshness | `MAX(Date_Key)` = **2026-12-02**; `MIN` = 2024-08-01 | verified 2026-12-03 (86 S1) |
| Row population | selling rows are **1.06%** of rows (421,548 of 39,873,036 in Nov 2026) | verified (86 S4) |
| Key columns | `Date_Key`, `Article_Key`, `Branch_Code_Key` | verified (87) |
| Measures | `Price_After_Discount_Exclude_VAT` (net sales), `Total_Quantity`, `Total_Discount_Exclude_VAT`, `Gross`, `Total_COGS`, `Margin` | verified (87) |
| Stock columns on the same row | `Stock_Quantity`, `Stock_Balance_Quantity`, `Stock_Available_Quantity`, `Stock_OnOrder_Quantity`, `Intransit_Quantity`, `Blocked_Quantity`, `Stock_Balance_Amount_Standard`, `Stock_Balance_Selling_Price` | verified (87) |
| Currency / VAT | THB; sales measures exclude VAT | verified (86 S9 wording "still excluding VAT") |

**Never-physical-grain warning.** The table mixes two row types. 98.66% of rows on 2026-11-30 were
stock-only and 0.88% carried both. A query without a selling-row filter is a query about stock, not
sales. Every sales measure is NULL on stock-only rows, so a naive `AVG` or `COUNT` over a measure
silently describes only the selling rows.

**Selling-row filter (mandatory).**

```sql
WHERE Total_Quantity IS NOT NULL AND Total_Quantity > 0
```

`Price_After_Discount_Exclude_VAT IS NOT NULL` is the equivalent money-side test verified in
report 86. Use the quantity test as the primary filter and never rely on `COUNT(*)`.

**Metric semantics (verified by arithmetic identity on 2026-11-30, report 86 S7/S9).**

| Measure | Definition | Never say |
|---|---|---|
| Net sales | `SUM(Price_After_Discount_Exclude_VAT)` | — |
| Discount | `SUM(Total_Discount_Exclude_VAT)` | — |
| `Gross` | **net sales + discount** (pre-discount amount, still excl VAT) | **Not profit.** Gross − net = discount, to the cent |
| `Margin` | **net sales − `Total_COGS`** (gross-profit amount) | Not "gross". Margin% = `Margin / net sales` |
| `Total_COGS` | the cost the fact carries | Cost basis (standard vs moving) is `[MISSING]` (86 limitation) |

On 2026-11-30 `Gross` = 43,693,357.97 against net 19,535,691.46 — printing `Gross` as profit
overstates profit by the discount, 2.2× that day.

**Allowed use.** Sales Out KPIs, net sales, quantity, discount, margin/COGS, channel, region,
category, product, model/model-colour, salesman, store, sqm, YoY, daily trend. Stock figures only as
a separate aggregate (§3).

**Boundary.** Stock is this plugin's read-only guest column set; the inventory domain owns stock
definitions and tools. Product attributes belong to `ai.dim_article`; branch attributes to
`ai.dim_branch`. The fact carries no invoice/ticket key and no member key — see §4.

### 2.2 `ai.daily_sales_snapshot` — the retired Postgres mirror

| Item | Value | Label |
|---|---|---|
| Columns | **132** (`columns/daily_sales_snapshot.md`) | verified (87) |
| What it is | name-level twin of the retired Postgres sales table (132 of 133 columns; no `id`) | verified (61, 85) |
| Grain | coarser than Postgres within (day, branch, item): 1.043 vs 1.144 rows per cell | verified Nov 2026 (85 §5.1) |
| Freshness | `MAX(sold_date)` = **2026-12-01**, `MIN` = 2024-07-01 | verified (86 S2/S6) |
| Cost | `cogs` is **100% NULL for November 2026** | verified (86 S13) |
| Access | restricted object under AIW-APR-015 | approval 2026-12-02 |

**It is not Sales Out.** Four measured reasons:

1. One day staler than the fact table (2026-12-01 vs 2026-12-02; 86, and 85 §7 on two run dates).
2. `cogs` empty for Nov 2026 → no cost and no margin from this table on that basis.
3. Postgres-shaped, so its 132 columns are the wrong dictionary for the fact's 56.
4. Grain differs from both Postgres and the fact.

What it is useful for: nothing in a user-facing Sales Out answer. It exists so the retired Postgres
shape stays readable under its approval. Do not query it to answer a business question, and do not
use it to "double-check" a fact figure inside the same answer.

### 2.3 `ai.dim_article` — product master

| Item | Value | Label |
|---|---|---|
| Columns | **66** (`columns/dim_article.md`) | verified (87) |
| Allowlisted by | sales, inventory, target, product, crm (5 toolsets) | verified (87 §3.1) |
| Key | `Article_Key` (nvarchar 100) — the fact's join key | verified as the declared join key (tools.yaml); one-row-per-key not measured here |
| Freshness | no date column in the 66; `ETL_Date` / `Updated_Date` do not exist on this table (they are on `dim_branch`) | verified (87) — `[MISSING: dimension refresh date]` |
| What it carries | model (`Article_Model`), model-colour (`Article_Model_Color`), `Color`, `Color_Name`, `Size`, `Size_Running`, brand, Level1–5 hierarchy, gender, season, aging zone, sales type, price, cost, vendor | verified (87) |

**Allowed use.** Every product attribute a Sales Out answer needs: "จำนวนรุ่น" = `Article_Model_Color`,
SKU = `Article_Key`, size, colour, brand, category hierarchy, vendor, product gender.

**Boundary.** Owned by mcg-product-agent. Do not report assortment counts from it as sales; counts
are product-master counts and the period-filtered count needs the fact join. `Color_Tone` is
unpopulated (100% NULL) — `color_trend_synapse` returns `Color` for it, so do not invent a tone
dimension.

### 2.4 `ai.dim_branch` — branch master

| Item | Value | Label |
|---|---|---|
| Columns | **143** (`columns/dim_branch.md`) | verified (87) |
| Allowlisted by | sales, inventory, target, crm (4 toolsets) | verified (87 §3.1) |
| Key | `Branch_Code_Key` — the fact's join key | verified as the declared join key (tools.yaml); uniqueness not measured here |
| Freshness | `Updated_Date`, `ETL_Date`, `Modify_Date`, `AI_ETL_Date` | verified (87); no measured max date |
| Holds | stores **and** customers — filter `Source_File_Code = 'S'` for physical stores | verified (tools.yaml `dim_branch_list_synapse`) |
| Channel | `Main_Channel` = OFFLINE/ONLINE. `Main_Channel_Text` is a **store-type** taxonomy (SHOP, CHAIN, LOCAL, SUPER STORE), never OFFLINE/ONLINE | verified (tools.yaml descriptions) |
| Region | `Regional_Text` (dynamic label set) | verified (tools.yaml) |
| Area | `Branch_SQM` is **already square metres** (numeric 18,6); `Branch_SQCM` is the sq-cm twin | verified (tools.yaml `dim_branch_list_synapse`) |

**Allowed use.** Channel split, region, province/district, cluster, space range, store area,
store name, salesman/manager/head-sales names.

**Boundary.** Shared dimension — inventory, target and CRM read the same rows but each filters it
differently. Region labels are dynamic and worded differently per source: never compare a region
name across sources; use the label this table returns.

### 2.5 `ai.fact_MB52` — current on-hand stock

| Item | Value | Label |
|---|---|---|
| Columns | **56** (`columns/fact_MB52.md`) | verified (87) |
| Allowlisted by | inventory only | verified (87 §3.1) |
| Grain | one snapshot date only ("current on-hand") | verified (tools.yaml `max_stock_date_synapse`, `stock_on_hand_synapse`) |
| Freshness | its own `Stock_Date`; anchor tool `max_stock_date_synapse` | verified (tools.yaml) |
| Key measures | `Stock_Total_Quantity`, `Stock_Total_Amount` (moving average), `Stock_Total_Amount_Standard`, `Stock_Total_Selling_Price`, plus the balance basis `Stock_Quantity` / `Stock_Amount` / `Stock_Amount_Standard` | verified (tools.yaml) |
| Identity | `Stock_Total_Quantity = Stock_Quantity + Intransit_Quantity + Blocked_Quantity` | verified 2026-09-22 in the tool description |

**Not Sales Out.** Owned by mcg-inventory-agent. The business "สต็อกคงเหลือ" figure is the **balance**
basis; `Stock_Total_*` is the total basis and runs ~1.84% higher. Label the basis in any answer.

**Boundary.** If a question needs stock and sales together, the answer is two aggregates — stock
from the inventory domain (or a separate fact aggregate), sales from the fact table — joined at a
coarse grain, never row-to-row.

### 2.6 `ai.fact_stock_month_ending` — month-end stock

| Item | Value | Label |
|---|---|---|
| Columns | **57** (`columns/fact_stock_month_ending.md`) | verified (87) |
| Allowlisted by | inventory only | verified (87 §3.1) |
| Date | `Stock_EOM_Date` — **always filter it** | verified (tools.yaml) |
| Measures | same `Stock_Total_*` / balance family as MB52, plus `Fashion_Grade_Text`, `Product_Status_Text` | verified (87) |

**Not Sales Out.** Inventory domain. Use for month-end stock trends; never for sales.

### 2.7 `ai.fact_po_sto` — purchase orders + stock transfer orders

| Item | Value | Label |
|---|---|---|
| Columns | **91** (`columns/fact_po_sto.md`) | verified (87) |
| Allowlisted by | inventory only | verified (87 §3.1) |
| Date | `Date_Key` | verified (87) |
| What it carries | PO header/line, vendor, PO quantity/value, GR (goods receipt) quantity/value, delivery and expected dates, STO fields, fabric attributes | verified (87) |

**Not Sales Out.** This is **Sales In** — the inventory / po-intake domain. If a user asks about
receiving, orders, or "ของเข้า", route to mcg-inventory-agent. Never add PO value to Sales Out.

### 2.8 `ai.fact_daily_sales_account` — company/invoice sales

| Item | Value | Label |
|---|---|---|
| Columns | **51** (`columns/fact_daily_sales_account.md`) | verified (87) |
| Allowlisted by | target only (`sales_query_synapse`) | verified (87 §3.1) |
| Grain | invoice-level | verified (tools.yaml `sales_query_synapse`) |
| Date | `Date_Key` | verified (87) |
| Measures | `Quantity`, `COGS`, `Discount`, `Net_Sales_BGP`, `GP`, `Rebate`, `Net_Sales_After_Rebate_Calculate`, `Margin` | verified (87) |
| Population | includes SI billing types Z210/Z220, **omits** Z250/Z260/Z860/ZC26/ZC83/ZC84 | verified (tools.yaml) |

**Not Sales Out.** Different population, different grain, different cost convention (`Net_Sales_BGP`
− `COGS` per the 2026-09-28 criterion). Never add or compare its totals with a Sales Out total
without labelling both.

⚠️ The `sales_query_synapse` description tells callers to "ALWAYS filter `Tax_Invoice_Date`", but
**`Tax_Invoice_Date` is not among the table's 51 catalogued columns** (report 87 §2.8). The date
column that exists is `Date_Key`. This is a description/column drift on the target side —
`[MISSING: confirmation of the intended date column]`. Do not write `Tax_Invoice_Date` until it
appears in a catalogue read.

### 2.9 `ai.dim_target_main_lines` — branch-level daily target

| Item | Value | Label |
|---|---|---|
| Columns | **5** (`columns/dim_target_main_lines.md`) | verified (87) |
| Allowlisted by | target only (`sales_query_synapse`) | verified (87 §3.1) |
| Content | `Target_Year`, `Target_Month`, `Branch_Code`, `Target_Date`, `Target_exc_vat` | verified (87) |
| Granularity | **branch × day only** — no category, channel, cluster, or last-year column | verified (tools.yaml) |
| VAT | target value is compared against an **incl-VAT** actual in the target tools | verified (tools.yaml `sales_target_vs_actual_synapse`) |

**Not in this plugin's data set.** There is no target table behind `retail_sales_synapse_tools` and no
target tool. Every target/achievement question routes to mcg-target-agent.

### 2.10 `ai.poc_fact_sales_with_crm` — member/CRM sales

| Item | Value | Label |
|---|---|---|
| Columns | **71** (`columns/poc_fact_sales_with_crm.md`) | verified (87) |
| Allowlisted by | crm only (`member_sales_agent_synapse`) | verified (87 §3.1) |
| Grain | sales line with customer/CRM attributes | verified (tools.yaml `member_kpi_overview_synapse`) |
| History | starts **2026-09-19** → no full prior year, so no YoY yet | verified (tools.yaml) |
| Cost | **no COGS column** → no margin | verified (tools.yaml) |
| Keys | invoice (`Sales_Order_No`) and member (`Customer_Code`) — the only allowlisted table with them | verified (tools.yaml) |
| Scope | the table is **all sales**; rows with no `Customer_Code` are non-member | verified (tools.yaml) |

**Not Sales Out**, and not this plugin's tool surface. Member vs non-member split, member tier,
frequency, RFM, member discount, returns, and any **ticket/ATV** question route to mcg-crm-agent.

⚠️ The backup table `ai.poc_fact_sales_with_crm_backup20261028_beforechangelogic` is out of scope and
must never be queried as a reporting source (report 87 §5).

---

## 3. The "do not combine" rule

| Never | Why |
|---|---|
| Sum or compare `fact_sales_and_stock_daily` with `daily_sales_snapshot` | Same nominal business, different objects. Snapshot is one day staler, has NULL `cogs` for Nov 2026, and a different grain |
| Join the fact to a stock table row-by-row on (Date_Key, Article_Key, Branch_Code_Key) | 34.2% of 2026-11-30 selling rows and 33.2% of Nov selling rows carry **no stock on the same row**. A row-to-row join silently drops a third of sales or a third of stock |
| Add `fact_daily_sales_account` (invoice/company sales) to Sales Out | Different billing-type population and grain |
| Add `fact_po_sto` value to any sales figure | Sales In vs Sales Out |
| Treat `poc_fact_sales_with_crm` net sales as company Sales Out | Different branch/scope coverage; no COGS; starts 2026-09-19 |
| Use a per-row `regional` / `regional_text` from the fact as the region grouping | Old and new taxonomies are mixed per row → an apparent large drop that is a regrouping |
| Quote `Gross` as profit | Gross = net + discount |

**When two sources must appear in one answer**, keep them as separate labelled sections, state each
source in business language, and never produce a single blended total.

---

## 4. Cross-source caveats carried into every answer

1. **Freshness 2026-12-02.** The fact's latest day is 2026-12-02 (as measured 2026-12-03). The newest
   day is provisional until it settles; say "ณ วันที่ …", not "ครบทั้งวัน". The snapshot's latest is
   2026-12-01 — a different anchor, which is why an anchor must come from the same source as the tool.
2. **Float precision.** All money/quantity measures are `float`/`decimal` as listed in
   `columns/`; the fact's measures are `decimal` and `int` in the catalogue, but the value proof
   against Postgres was done on the snapshot, whose money columns are `float`. Aggregates are
   approximate at the cent; **no cent-level reconciliation claim** (85 §6).
3. **COGS basis.** The fact shares the snapshot's cost basis. That basis differs from the retired
   Postgres table by **+0.586%** on November COGS and moves margin% by 0.21 pp (85 §5.3). The basis
   itself (standard vs moving cost) is `[MISSING]` (86 limitation).
4. **Zero-cost rows.** `Total_COGS` is non-zero on 98.1% of 2026-11-30 selling rows; on the 1.9%
   balance `Margin` equals net sales, so a margin% can be overstated by those rows (86 data quality).
5. **Region labels.** Dynamic, source-specific, and mixed per row on the fact. Group from
   `dim_branch.Regional_Text`; reconcile region rows against the company total before reporting.
6. **Channel.** `dim_branch.Main_Channel` is the OFFLINE/ONLINE truth used by every fixed tool. The
   fact also carries a `main_channel` column, but its population is **not verified** in the reports
   read — `[MISSING: fact.main_channel coverage]`. Do not switch to it without checking.
7. **Ticket / ATV.** The fact has `Total_Ticket`, but it is **not a basket count**: it tracks sold
   units almost 1:1 (2026-06: 557,208 vs 552,651 units, ratio 1.008), and the `ai` schema has no
   invoice key on the fact. Ticket counts and ATV cannot be computed from Sales Out; route them to
   the CRM agent, which has the invoice key.
8. **Member.** The fact has no member column. Member vs non-member split is CRM-domain only.
9. **Target.** Branch-day only, incl-VAT denominator, and absent from this plugin's toolset.
   Route every target/achievement question.
10. **Snapshot restricted.** Reading `daily_sales_snapshot` is an approved-but-restricted operation
    (AIW-APR-015). It has no role in answering a business question in this plugin.

---

## 5. Which table for which question

| Question | Use | Route if not here |
|---|---|---|
| Sales, revenue, net sales, quantity | fact table | — |
| Discount %, COGS, margin % | fact table (`Margin` = net − `Total_COGS`) | — |
| Channel, region, province, cluster | fact + `dim_branch` | — |
| Product, model, model-colour, size, colour, brand, hierarchy, vendor | fact + `dim_article` | — |
| Salesman / manager / head sales | fact + `dim_branch` (OFFLINE) | — |
| Store area, sales per sqm | fact + `dim_branch.Branch_SQM` | — |
| YoY | fact, same number of days | — |
| Member vs non-member, member tier, RFM, member discount, return | — | mcg-crm-agent (`poc_fact_sales_with_crm`) |
| Ticket count, ATV, UPT | — | mcg-crm-agent (only allowlisted table with an invoice key) |
| Target, achievement %, GP vs target | — | mcg-target-agent (`fact_daily_sales_account` / `dim_target_main_lines`) |
| Stock on hand, stock aging, stock movement | separate aggregate only | mcg-inventory-agent (`fact_MB52`, `fact_stock_month_ending`) |
| PO, STO, receiving, "ของเข้า" | — | mcg-inventory-agent (`fact_po_sto`) |
| Product master counts, assortment | `dim_article` counts | mcg-product-agent for master-only questions |
