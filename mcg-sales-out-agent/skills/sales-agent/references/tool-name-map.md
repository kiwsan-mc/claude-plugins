# Tool-name map — pre-migration (Postgres) → current (Synapse)

<!-- tool-name-guard: historical -->
<!-- This file is the one place in the plugin allowed to name the retired tools.
     The guard at tool-name-guard/check_tool_names.py exempts it by this marker. -->

**Baseline:** commit `e275c012590352298091f4656220eb46cdb5a6a0` — the last pre-migration
`mcg-sales-agent`. **Derived:** 2026-12-03.

The old names below were extracted mechanically from that commit's 17 `SKILL.md` frontmatter
`tools:` lists (the `mcp__…__` prefix stripped), plus one prose-only name (`pg_search_columns`). The
fixture `tool-name-guard/old_tool_names.json` carries the list, the map, and the per-skill extraction.

**Baseline totals:** 30 distinct tool entries across 17 skills = 27 old Postgres tools + 2 already-current
product tools (`product_query_synapse`, `product_schema_cheatsheet_synapse`) + `AskUserQuestion`
(not an MCP tool). 25 old tools map one-to-one to a `_synapse` tool; 2 were removed with no
replacement; `pg_search_columns` is prose-only.

## Server prefix

| | Value |
|---|---|
| Old | `mcp__plugin_mcg-sales-agent_mcg-toolbox-pg__` |
| New | `mcp__plugin_mcg-sales-out-agent_mcg-sales-out-agent__` |

`mcg-sales-out-agent` is the **plugin-local alias** for the `retail_sales_synapse_tools` toolset on
the `mcg-synapse` source. It is not the same alias string as `mcg-executive-agent`'s `synapse-sales`;
both point at the same endpoint and key. The tool names inside the prefix are unchanged by the
plugin alias — they are the `*_synapse` names below.

> ⚠️ **A name in this map is not automatically a callable tool.** The `_synapse` names for the
> fact-based measures (`max_sold_date_synapse`, `dashboard_*_synapse`, `top_*_synapse`,
> `*_ranking_synapse`, …) exist on the server but are **not in any Sales Out `tools:` list** — see
> `tool-table-map.md`. Their replacements here are historical; answer from the snapshot with raw
> `sales_agent_synapse` SQL (`query-templates.md`).

## Source note (2026-12-03 final decision)

Names and sources are two different questions:

| Tool | Name is current? | Safe for Sales Out? |
|---|---|---|
| `sales_agent_synapse` | yes | **yes** — the snapshot path, raw SQL |
| `retail_sales_schema_cheatsheet_synapse`, `search_columns_synapse` | yes | metadata only |
| `max_sold_date_synapse` | yes | **no** — reads the fact table (2026-12-02), not the snapshot (2026-12-01) |
| `dashboard_*`, `top_*`, `regional_*`, `ecom_*`, `geo_*`, `store_*`, `pricing_*`, `vendor_*`, `color_*`, `discount_*`, `mcl_*`, `sales_per_sqm_*`, `sales_by_gender_*`, `subchannel_*`, `top_models_*` | yes | **no** — all read the fact table |
| `dim_*_list_synapse`, `dim_*_summary_synapse` | yes | dimension lookup only |

## Map

| Old (Postgres, `mcg-toolbox-pg`) | New (`mcg-sales-out-agent`) |
|---|---|
| `color_trend` | `color_trend_synapse` |
| `dashboard_by_channel` | `dashboard_by_channel_synapse` |
| `dashboard_kpi_overall` | `dashboard_kpi_overall_synapse` |
| `dim_branch_list` | `dim_branch_list_synapse` |
| `dim_branch_summary` | `dim_branch_summary_synapse` |
| `dim_channel_list` | `dim_channel_list_synapse` |
| `dim_product_list` | `dim_product_list_synapse` |
| `dim_product_summary` | `dim_product_summary_synapse` |
| `dim_salesman_list` | `dim_salesman_list_synapse` |
| `dim_vendor_list` | `dim_vendor_list_synapse` |
| `discount_margin_by_category` | `discount_margin_by_category_synapse` |
| `ecom_platform_breakdown` | `ecom_platform_breakdown_synapse` |
| `geo_district_top` | `geo_district_top_synapse` |
| `max_sold_date` | `max_sold_date_synapse` |
| `mcl_hierarchy` | `mcl_hierarchy_synapse` |
| `member_vs_nonmember` | **removed** — no member column on the Sales Out fact. Member splits live in `ai.poc_fact_sales_with_crm` behind **mcg-crm-agent** (`member_kpi_overview_synapse`). |
| `pg_describe_table` | `retail_sales_schema_cheatsheet_synapse` / `search_columns_synapse` |
| `pg_list_tables` | `retail_sales_schema_cheatsheet_synapse` / `search_columns_synapse` |
| `pg_search_columns` | `search_columns_synapse` |
| `pricing_sales_type` | `pricing_sales_type_synapse` |
| `regional_sales_yoy` | `regional_sales_yoy_synapse` |
| `sales_agent` | `sales_agent_synapse` |
| `sales_out_vs_target_base` | **removed** — no target tool in `retail_sales_synapse_tools` and no target table in this plugin. Route to **mcg-target-agent** (`sales_target_vs_actual_synapse`). |
| `sales_per_sqm_top` | `sales_per_sqm_top_synapse` |
| `store_cluster_comparison` | `store_cluster_comparison_synapse` |
| `top_products` | `top_products_synapse` |
| `top_salesmen` | `top_salesmen_synapse` |
| `vendor_ranking` | `vendor_ranking_synapse` |

## Not renamed — keep as is

| Entry | Why |
|---|---|
| `AskUserQuestion` | A client tool, not an MCP tool. Not part of the migration. |
| `product_query_synapse`, `product_schema_cheatsheet_synapse` | Already Synapse names at the baseline (they belong to `mcg-product-agent`'s `synapse-product` server). They stay exactly as written. |

## Do not use `describe_table_synapse`

`describe_table_synapse` **exists** in `retail_sales_synapse_tools` and is **broken**: its statement
fails on its own string assembly and returns nothing (A08 report 12, F-01). It is not a renamed
equivalent of `pg_describe_table`, and it must not appear in any `tools:` list or be called.

Use instead:

- `retail_sales_schema_cheatsheet_synapse()` — once per conversation; the four objects and their
  columns;
- `search_columns_synapse(schema='ai', pattern='%…%')` — one column at a time;
- `references/columns/<table>.md` — the verified 728-column dictionary.

## The screenshot case

A screenshot from a live session showed the skill calling **`max_sold_date`**. The correct **name**
is **`max_sold_date_synapse`**, with `limit_rows=1`. The old name resolves to nothing on
`mcg-sales-out-agent`, so the call fails and every downstream date is wrong. This is why the guard
treats a bare old name in a prompt or example as a failure, not a typo.

⚠️ **The name is right, but the source is wrong for Sales Out.** `max_sold_date_synapse` reads
`ai.fact_sales_and_stock_daily` and returns **2026-12-02**. Sales Out is
`ai.daily_sales_snapshot`, whose latest date is **2026-12-01**. The Sales Out anchor is the raw
query in `query-templates.md` QT-01 (`SELECT MAX(sold_date) FROM ai.daily_sales_snapshot`), not this
tool. `sales-agent` no longer declares `max_sold_date_synapse`; the other skills must not use it as
a Sales Out anchor either.

## Enforcement

- `tool-name-guard/check_tool_names.py` scans every `skills/**/SKILL.md` for every old name in the
  fixture, plus the old server prefix. Run it from the plugin root.
- `tool-name-guard/tests/test_check_tool_names.py` — 21 tests: the scanner's rules, the real skills,
  the fixture's integrity, and a baseline-parity test that re-extracts the old names from
  `e275c01` (skipped when that commit is not present).
- Historical mentions are allowed only with a marker: `<!-- tool-name-guard: historical -->` in the
  first ten lines of a file, or `<!-- historical -->` on a line. This file carries the file marker.
