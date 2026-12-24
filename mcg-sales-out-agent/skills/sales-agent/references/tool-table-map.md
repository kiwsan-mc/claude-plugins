# Tool → table → metric map — `retail_sales_synapse_tools`

The fixed tools in the `retail_sales_synapse_tools` toolset: what each reads, what it returns, and
why the fact-based ones cannot answer a Sales Out question. **The fact-based ones are not in any
Sales Out `tools:` list, so the model cannot call them.** Source:
`ai-gateway/container-apps/mcp-toolbox/tools.yaml`, toolset `retail_sales_synapse_tools`. Column
names verified against `reports/data/87-synapse-allowlist-columns.md`.

**The source split that governs this map**

| Path | Table | Sales Out? |
|---|---|---|
| Raw `sales_agent_synapse` SQL | `ai.daily_sales_snapshot` | **Yes — the only path** |
| Every fixed measure tool below | `ai.fact_sales_and_stock_daily` | **No** — separate population |
| The `dim_*` tools | `ai.dim_article` / `ai.dim_branch` | Dimension lookup only |
| Metadata tools | `INFORMATION_SCHEMA` | No business measure |

**Reading the "Sales Out?" column**

- **Yes (raw)** — the snapshot path, via `sales_agent_synapse`.
- **No — fact** — a fixed measure tool that reads `ai.fact_sales_and_stock_daily`.
  **Not in any Sales Out `tools:` list.** No skill in this plugin declares one, so the model
  cannot call it. To answer a question below, write the raw SQL in `query-templates.md`
  (the "Fixed tool: none" line on each template).
- **Dim only** — a dimension listing; safe for lookup, holds no sales measure.
- **Metadata** — catalogue/column tool; returns no business measure.

**Enforcement:** `tool-name-guard/check_tool_names.py` fails when any name in the fixture's
`fact_tools` (this map's "No — fact" rows) appears in a `tools:` list.

---

## 1. Metadata and raw query

| Tool | Table(s) | Metric / purpose | Caveat | Sales Out? |
|---|---|---|---|---|
| `sales_agent_synapse` | `ai.daily_sales_snapshot`, `ai.fact_sales_and_stock_daily`, `ai.dim_article`, `ai.dim_branch` | Read-only ad-hoc T-SQL (`SELECT`/`WITH` only) | Config-level allowlist guard (`THROW 50001`) for any other object; 1,000-row cap. **Sales Out uses the snapshot only** — every template is in `query-templates.md` | **Yes (raw)** |
| `retail_sales_schema_cheatsheet_synapse` | `INFORMATION_SCHEMA.COLUMNS` for the 4 objects | Column names + types | Once per conversation before the first raw query. 397 columns over the four objects; internal `TOP` floor 1,000 | Metadata |
| `search_columns_synapse` | `INFORMATION_SCHEMA.COLUMNS`, schema `ai` | Find a column by `LIKE` pattern | Returns every `ai` table's columns; filter on `TABLE_NAME` | Metadata |
| `describe_table_synapse` | `ai.fact_sales_and_stock_daily`, `ai.dim_article`, `ai.dim_branch` | Curated descriptions | **Broken** — its statement fails on its own string assembly and returns nothing (A08 report 12, F-01). Do not call it | Metadata (do not use) |
| `max_sold_date_synapse` | **fact** | Anchor: `max_date` 2026-12-02, month/FY ranges | **Not the Sales Out anchor.** It reads `Date_Key` on the fact table, one day ahead of the snapshot (2026-12-01). Use QT-01 raw SQL. **Not in any Sales Out `tools:` list** | **No — fact** |

---

## 2. Fixed measure tools — all fact-based, none callable from a Sales Out skill

Every tool in this table reads `ai.fact_sales_and_stock_daily` (and joins a dimension). Their
numbers are a different population from Sales Out and must not be presented as Sales Out.
**None of them is in a Sales Out `tools:` list** — the model cannot call one. Where a skill needs
the measure, its own body carries raw `sales_agent_synapse` SQL against the snapshot; the
"Fixed tool: none" line on each template in `query-templates.md` marks the same point.

| Tool | Table(s) | Metric / purpose | Caveat | Sales Out? |
|---|---|---|---|---|
| `dashboard_kpi_overall_synapse` | fact | Company net sales, qty, discount, gross, COGS + YoY | Fact population; `gross` is pre-discount, not profit; no ticket/ATV | No — fact |
| `dashboard_by_channel_synapse` | fact + `dim_branch` | KPI by OFFLINE/ONLINE + YoY | Fact population; channel from `dim_branch.Main_Channel` | No — fact |
| `discount_margin_by_category_synapse` | fact + `dim_article` | Discount% / margin% by Level3 + YoY | Fact population; margin on `Total_COGS`, which is **not** the snapshot's `cogs` | No — fact |
| `subchannel_breakdown_synapse` | fact + `dim_branch` | Net sales/qty by `Sub_Channel_Text` + YoY | Fact population | No — fact |
| `top_models_synapse` | fact + `dim_article` | Top 50 model / model-colour | Fact population | No — fact |
| `sales_by_gender_synapse` | fact + `dim_article` | Sales by product gender + YoY | Fact population | No — fact |
| `regional_sales_yoy_synapse` | fact + `dim_branch` | Net sales by region + YoY + margin% | Fact population; region labels dynamic | No — fact |
| `ecom_platform_breakdown_synapse` | fact + `dim_branch` | Online platform split + YoY | Fact population; platform from branch text | No — fact |
| `top_products_synapse` | fact + `dim_article` | Top 10 by net sales | Fact population; `product` = `Article_Model`, a model | No — fact |
| `top_salesmen_synapse` | fact + `dim_branch` | Top 10 salesmen (OFFLINE) + YoY | Fact population; no qty/tickets | No — fact |
| `sales_per_sqm_top_synapse` | fact + `dim_branch` | Top 5 by sales/m² (OFFLINE, ≥50 m²) | Fact population; **no `min_sqm` parameter** | No — fact |
| `pricing_sales_type_synapse` | fact + `dim_article` | Net sales, qty, ASP, discount%, margin% by sales type | Fact population | No — fact |
| `vendor_ranking_synapse` | fact + `dim_article` | Top 10 vendors | Fact population; `sku_count` is approximate over unfiltered fact rows | No — fact |
| `geo_district_top_synapse` | fact + `dim_branch` | Top 15 districts (OFFLINE) | Fact population | No — fact |
| `color_trend_synapse` | fact + `dim_article` | Top 15 colours + YoY | Fact population; `col_tone` = `Color` because `Color_Tone` is NULL | No — fact |
| `store_cluster_comparison_synapse` | fact + `dim_branch` | Cluster / space-range comparison | Fact population; cluster populated on a minority of branches | No — fact |
| `mcl_hierarchy_synapse` | fact + `dim_article` | Level1–4 drill-down | Fact population; counts approximate over unfiltered fact rows | No — fact |

### Why "no"

The fact table mixes two row types: on 2026-11-30, 98.66% of rows were stock-only and only 0.88%
carried both sales and stock (report 86). A "sales" number from it is either filtered to 1.06% of
rows or it is not a sales number. The snapshot holds sales rows only. They are different
populations; neither can stand in for the other.

### Cost is not a bridge

The fact carries `Total_COGS`, `Gross` and `Margin` — the only table in the allowlist with all
three. That makes it tempting as a cost source for the snapshot's NULL `cogs`. It is a **different
source and a different cost basis**, so it may appear only as a labelled comparison, never as the
Sales Out figure and never joined into a Sales Out total (report 88).

---

## 3. Dimension-only tools — safe for lookup

| Tool | Table(s) | Purpose | Caveat | Sales Out? |
|---|---|---|---|---|
| `dim_branch_list_synapse` | `ai.dim_branch` | Branch, province, district, region, cluster, space range, sqm | Physical stores only (`Source_File_Code='S'`); `Branch_SQM` already m² | Dim only |
| `dim_product_list_synapse` | `ai.dim_article` | Article, brand, Level1–4, colour, aging, sales type, vendor | No sales measure; `color_tone` = `Color` | Dim only |
| `dim_channel_list_synapse` | `ai.dim_branch` | Distinct `Main_Channel` × `Channel_Store_Sub_2` | Derived from the branch master | Dim only |
| `dim_vendor_list_synapse` | `ai.dim_article` | Vendor code + name | Distinct vendors from the master | Dim only |
| `dim_salesman_list_synapse` | `ai.dim_branch` | Salesman → manager | Branch/area level | Dim only |
| `dim_branch_summary_synapse` | `ai.dim_branch` | Branch count + average sqm by dimension | NULL dimensions group under `(not set)` | Dim only |
| `dim_product_summary_synapse` | `ai.dim_article` | SKU / model / model-colour counts | Approximate counts; re-count exactly if a count is the answer | Dim only |

The `dim_*` tools read only the dimension tables, so they are safe alongside a snapshot query. They
still do not carry a sales measure: use them to resolve a name, then query the snapshot.

---

## 4. Tools that are not in this toolset — and where that question goes

| Question | Not here because | Route |
|---|---|---|
| Member tier, RFM, frequency, member discount, return, invoice | `poc_fact_sales_with_crm` is behind `member_crm_synapse_tools` | **mcg-crm-agent** |
| Target, achievement, GP vs target | `fact_daily_sales_account` + `dim_target_main_lines` are behind `sales_target_synapse_tools` | **mcg-target-agent** |
| Stock on hand, stock aging, PO, STO | `fact_MB52` / `fact_stock_month_ending` / `fact_po_sto` are behind `inventory_synapse_tools` | **mcg-inventory-agent** |
| Product master analytics with no sales measure | `product_query_synapse` is behind `product_master_synapse_tools` | **mcg-product-agent** |

---

## 5. What the Sales Out path can and cannot return

| Can return (snapshot) | Cannot return (snapshot) |
|---|---|
| Net sales, quantity, receipts, ATV, UPT | COGS / margin / gross profit **from 2026-11-01** |
| Discount, list price | Stock on hand / aging |
| Channel, store type, region (via branch master), province, district | Target / achievement |
| Product, model, model-colour, size, colour, brand, MCL, vendor | Invoice-level / CRM per-person view |
| Salesman, manager | Cost on the `standard_cost_adj` basis after 2026-10-31 |
| Store area, sales per sqm | — |
| Member vs non-member aggregate | — |
| Daily trend, YoY | — |
