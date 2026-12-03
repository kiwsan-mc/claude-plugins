# Tool → table → metric map — `retail_sales_synapse_tools`

The 29 fixed tools this plugin calls, what each reads, what it returns, and the caveat that changes
how you report it. Source: `ai-gateway/container-apps/mcp-toolbox/tools.yaml`, toolset
`retail_sales_synapse_tools` (29 tools). Column names verified against
`reports/data/87-synapse-allowlist-columns.md`.

**Reading the "Sales Out?" column**

- **Fact** — reads `ai.fact_sales_and_stock_daily`. This is Sales Out.
- **Fact + dim** — Sales Out measures joined to a dimension.
- **Dim only** — a dimension listing; no sales measure.
- **Metadata** — catalogue/column tool; returns no business measure.
- **Not Sales Out** — the tool exists in this toolset but does not answer a Sales Out question.

---

## 1. Metadata and raw query

| Tool | Table(s) | Metric / purpose | Caveat | Sales Out? |
|---|---|---|---|---|
| `retail_sales_schema_cheatsheet_synapse` | `INFORMATION_SCHEMA.COLUMNS` for 4 objects | Column names + types for `fact_sales_and_stock_daily`, `daily_sales_snapshot`, `dim_article`, `dim_branch` | Mandatory once per conversation before the first raw query. Returns catalogue rows only. 397 columns across the four objects; the internal `TOP` floor is 1,000, so a low `limit_rows` cannot truncate the list | Metadata |
| `search_columns_synapse` | `INFORMATION_SCHEMA.COLUMNS`, schema `ai` | Find a column by `LIKE` pattern | Returns every `ai` table's columns, not only the allowlist. Filter on `TABLE_NAME` yourself | Metadata |
| `describe_table_synapse` | `ai.fact_sales_and_stock_daily`, `ai.dim_article`, `ai.dim_branch` | Curated column descriptions | **Broken** — its statement fails on its own string assembly and returns nothing (A08 report 12, F-01). Do not call it. Use the cheatsheet / `search_columns_synapse` | Metadata (do not use) |
| `sales_agent_synapse` | `ai.fact_sales_and_stock_daily`, `ai.dim_article`, `ai.dim_branch`, `ai.daily_sales_snapshot` | Read-only ad-hoc T-SQL (`SELECT`/`WITH` only) | Config-level allowlist guard (`THROW 50001`) for any other object; 1,000-row cap; the snapshot is allowlisted but is **not** Sales Out. Use the templates in `query-templates.md` | Fact (raw) |

---

## 2. Fact-based KPI tools

| Tool | Table(s) | Metric / purpose | Caveat | Sales Out? |
|---|---|---|---|---|
| `max_sold_date_synapse` | fact | Anchor: `max_date`, `month_start`, `current_fy`, `fy_curr_start`, `fy_prev_start`, `same_day_prev` | Call `limit_rows=1` once per conversation. It reads the fact's `Date_Key`, so the anchor is the Sales Out anchor (2026-12-02 as measured 2026-12-03). The newest day is provisional | Fact |
| `dashboard_kpi_overall_synapse` | fact | Company net sales, qty, discount, gross, COGS with YoY | **No ticket/ATV** (no invoice key; `Total_Ticket` is not a basket count). **No member KPI** — member lives in the CRM table. `gross` here is the pre-discount amount, not profit | Fact |
| `dashboard_by_channel_synapse` | fact + `dim_branch` | KPI by OFFLINE/ONLINE with YoY | Channel comes from `dim_branch.Main_Channel`. **No ticket/ATV**. `Main_Channel_Text` is store-type, not channel | Fact + dim |
| `discount_margin_by_category_synapse` | fact + `dim_article` | Discount% and margin% by Level3 category, with YoY | Category is `Level3_Item_Category_Text`. Discount divides by `Gross`; margin = (net − COGS)/net. **No ticket/ATV** | Fact + dim |
| `subchannel_breakdown_synapse` | fact + `dim_branch` | Net sales and qty by `Sub_Channel_Text`, with YoY | Sub-channel from the branch master. **No ticket/ATV** | Fact + dim |
| `top_models_synapse` | fact + `dim_article` | Top 50 by net sales at `model` or `model_color` grain, with qty and margin% | `grain` parameter selects the column. Models come from `dim_article`; the fact has no model column. `model_color` is what Thai "จำนวนรุ่น" means | Fact + dim |
| `sales_by_gender_synapse` | fact + `dim_article` | Net sales and qty by product gender, with YoY | Gender is `dim_article.Gender_Text`; the fact has a `gender` column but the tool uses the master | Fact + dim |
| `regional_sales_yoy_synapse` | fact + `dim_branch` | Net sales by region with YoY and margin% | Region from `dim_branch.Regional_Text`; `Main_Channel` splits online. **Labels are dynamic and source-specific** — read them, never carry a name over. **No ticket/ATV**. Reconcile region rows against the company total | Fact + dim |
| `ecom_platform_breakdown_synapse` | fact + `dim_branch` | Online platform split by net sales, qty, discount%, with YoY | Platform = `dim_branch.Branch_Text` for `Main_Channel='ONLINE'`, because `Channel_Store_Sub_2` collapses online branches to `Other`/`OMNI` | Fact + dim |
| `top_products_synapse` | fact + `dim_article` | Top 10 by net sales with margin% and discount% | `category` = Level3; `product` = **`Article_Model`**, i.e. a model, not a product type. Label accordingly | Fact + dim |
| `top_salesmen_synapse` | fact + `dim_branch` | Top 10 salesmen by net sales with YoY (OFFLINE) | Returns salesman / manager / net sales only — **no tickets, no qty, no ATV**. Salesman is branch/area level, not a till operator | Fact + dim |
| `sales_per_sqm_top_synapse` | fact + `dim_branch` | Top 5 branches by sales per m² (OFFLINE, `Branch_SQM >= 50`) | `Branch_SQM` is already m². Annualised as `net_sales / days_with_data × @days_in_month` (default 31). **No `min_sqm` parameter** — stores under 50 m² are excluded by the tool | Fact + dim |
| `pricing_sales_type_synapse` | fact + `dim_article` | Net sales, qty, ASP, discount%, margin% by `Sales_Type_Text` | Sales type is on the product master (NORMAL / ONE-PRICED / CLEARANCE). ASP = net/qty | Fact + dim |
| `vendor_ranking_synapse` | fact + `dim_article` | Top 10 vendors by net sales with COGS, qty, SKU count, margin% | `sku_count` is `APPROX_COUNT_DISTINCT` over the period's fact rows **without a selling-row filter**, so it counts articles present in the period, not articles sold. Re-count exactly (QT-23) if the count is the answer | Fact + dim |
| `geo_district_top_synapse` | fact + `dim_branch` | Top 15 districts by net sales with branch count (OFFLINE) | District/province from `Changwat_Th`/`Amphoe_Th`. Applies a `Price_After_Discount_Exclude_VAT IS NOT NULL` filter. **No ticket measure** | Fact + dim |
| `color_trend_synapse` | fact + `dim_article` | Top 15 colours by net sales with YoY | Groups `Color_Name`; returns `Color` for `col_tone` because `Color_Tone` is 100% NULL. Do not present it as a tone | Fact + dim |
| `store_cluster_comparison_synapse` | fact + `dim_branch` | Cluster / space-range comparison with average sales per branch | Cluster and `Space_Range` are populated on a minority of branches; `branches` is approximate. Say so before ranking | Fact + dim |
| `mcl_hierarchy_synapse` | fact + `dim_article` | Level1–4 drill-down with net sales, qty, SKU count, model-colour count | Counts are `APPROX_COUNT_DISTINCT` over the period's fact rows **without a selling-row filter** — not "sold" counts. Re-count exactly when a count is the answer | Fact + dim |

---

## 3. Dimension-only tools

| Tool | Table(s) | Metric / purpose | Caveat | Sales Out? |
|---|---|---|---|---|
| `dim_branch_list_synapse` | `ai.dim_branch` | Branch code + name + province + district + region + cluster + space range + sqm | Physical stores only (`Source_File_Code='S'`). `Branch_SQM` is already m²; never divide by 100 again. 1,609 unnamed site codes are ordered after the named stores. Region labels dynamic | Dim only |
| `dim_product_list_synapse` | `ai.dim_article` | Article, brand, Level1–4, colour, aging zone, sales type, vendor | Product master only — no sales measure. `color_tone` is `Color` (short code); the table has no `Color_Tone` value | Dim only |
| `dim_channel_list_synapse` | `ai.dim_branch` | Distinct `Main_Channel` × `Channel_Store_Sub_2` combinations | There is no channel master table; this is derived from the branch master. `Main_Channel_Text` is the SAP customer channel, not OFFLINE/ONLINE | Dim only |
| `dim_vendor_list_synapse` | `ai.dim_article` | Vendor code + name | Distinct vendors from the product master; a vendor with no current article may be absent | Dim only |
| `dim_salesman_list_synapse` | `ai.dim_branch` | Salesman → manager list | Branch/area level, physical stores only. No per-transaction salesman | Dim only |
| `dim_branch_summary_synapse` | `ai.dim_branch` | Branch count + average sqm by region / cluster / province / space range | Branches with a NULL dimension group under `(not set)` — a large share of stores have no `Regional_Text`. An unknown `group_by` returns no rows, not a fallback | Dim only |
| `dim_product_summary_synapse` | `ai.dim_article` | SKU / model / model-colour counts by category, brand, Level1, aging zone, sales type | Counts are `APPROX_COUNT_DISTINCT`; re-count exactly if a count is the answer. **"จำนวนรุ่น" = `model_color_count`** — never report `sku_count` or `model_count` for it | Dim only |

---

## 4. Tools that are not in this toolset — and where that question goes

| Question | Not here because | Route |
|---|---|---|
| Member vs non-member, member tier, RFM, member discount, return | `poc_fact_sales_with_crm` is behind `member_crm_synapse_tools` (mcg-crm-agent) | **mcg-crm-agent** |
| Ticket count, ATV, UPT | The fact has no invoice key. The CRM table is the only allowlisted table with one | **mcg-crm-agent** |
| Target, achievement, GP vs target | `fact_daily_sales_account` + `dim_target_main_lines` are behind `sales_target_synapse_tools` (mcg-target-agent) | **mcg-target-agent** |
| Stock on hand, stock aging, PO, STO | `fact_MB52` / `fact_stock_month_ending` / `fact_po_sto` are behind `inventory_synapse_tools` (mcg-inventory-agent) | **mcg-inventory-agent** |
| Product master analytics with no sales measure | `product_query_synapse` is behind `product_master_synapse_tools` | **mcg-product-agent** |

---

## 5. What no tool in this set returns

| Missing | Consequence for an answer |
|---|---|
| Invoice / ticket key | No ticket count, ATV or UPT from Sales Out. `Total_Ticket` is a unit-like counter, not a basket count |
| Member key | No member split from Sales Out |
| Target | No achievement % from Sales Out |
| Cost basis label | `Total_COGS` is the fact's cost; standard vs moving is `[MISSING]` |
| Incl-VAT sales | Stored excl VAT only; ×1.07 is a conversion, not data |
| `Stock_Total_*` | Not on the fact; the total-basis stock measure is inventory-domain only |
| List price per sale | `price_sign` does not exist here; `Gross` is net + discount, and `Tag_Price`/`Selling_Price` on the product master are per article, not per sale |
