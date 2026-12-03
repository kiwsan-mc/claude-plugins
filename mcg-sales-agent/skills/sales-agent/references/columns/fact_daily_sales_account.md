# `ai.fact_daily_sales_account` — column dictionary

Generated from `reports/data/87-synapse-allowlist-columns.md` §2 (catalogue read 2026-12-03T10:43:56Z, `search_columns_synapse`, `schema='ai'`, `pattern='%'`). Names and casing are exactly as the catalogue returns them: the dimensions are PascalCase, the facts mostly snake_case. A query that guesses the casing fails.

- Columns: **51**
- Allowlisted by: `synapse-target` (sales_query_synapse)
- Ordinal is the catalogue's returned order, not a stored column.
- Length is `—` for every non-character type (`CHARACTER_MAXIMUM_LENGTH` is null).

| # | Column | Type | Length | Nullable |
|---:|---|---|---:|---|
| 1 | `Date_Key` | date | — | YES |
| 2 | `Day_Of_Week_Text` | nvarchar | 500 | YES |
| 3 | `FY_Year_Text` | varchar | 14 | YES |
| 4 | `Branch_Code_Key` | nvarchar | 4000 | YES |
| 5 | `Branch3_Text` | nvarchar | 4000 | YES |
| 6 | `custgrp_1_desc` | nvarchar | 4000 | YES |
| 7 | `custgrp3_desc` | nvarchar | 4000 | YES |
| 8 | `cust_group_name` | nvarchar | 4000 | YES |
| 9 | `custgrp4_desc` | nvarchar | 4000 | YES |
| 10 | `customer_group_s2_text` | nvarchar | 4000 | YES |
| 11 | `main_channel` | varchar | 7 | YES |
| 12 | `salesman` | nvarchar | 4000 | YES |
| 13 | `salesman_name` | nvarchar | 4000 | YES |
| 14 | `sales_manager` | nvarchar | 4000 | YES |
| 15 | `sales_manager_name` | nvarchar | 4000 | YES |
| 16 | `Province` | nvarchar | 4000 | YES |
| 17 | `regional` | nvarchar | 4000 | YES |
| 18 | `regional_text` | nvarchar | 4000 | YES |
| 19 | `Promotion_Id` | nvarchar | 4000 | YES |
| 20 | `Article_Key` | nvarchar | 4000 | YES |
| 21 | `Article_Text` | nvarchar | 4000 | YES |
| 22 | `gender` | nvarchar | 4000 | YES |
| 23 | `product` | varchar | 22 | YES |
| 24 | `category` | nvarchar | 4000 | YES |
| 25 | `sub_brand_text` | nvarchar | 4000 | YES |
| 26 | `shape_1_text` | nvarchar | 4000 | YES |
| 27 | `shape_2_text` | nvarchar | 4000 | YES |
| 28 | `shape_3_text` | nvarchar | 4000 | YES |
| 29 | `product_group_text_2` | nvarchar | 4000 | YES |
| 30 | `col_name` | nvarchar | 4000 | YES |
| 31 | `col_tone` | nvarchar | 4000 | YES |
| 32 | `design_text` | nvarchar | 4000 | YES |
| 33 | `theme_text` | nvarchar | 4000 | YES |
| 34 | `new_season_text` | nvarchar | 4000 | YES |
| 35 | `new_season_yr` | int | — | YES |
| 36 | `asset_type` | nvarchar | 4000 | YES |
| 37 | `asset_type_text` | nvarchar | 4000 | YES |
| 38 | `New_Collection` | nvarchar | 4000 | YES |
| 39 | `Collection_Group` | nvarchar | 4000 | YES |
| 40 | `Quantity` | real | — | YES |
| 41 | `COGS` | float | — | YES |
| 42 | `Discount` | decimal | — | YES |
| 43 | `Net_Sales_BGP` | decimal | — | YES |
| 44 | `GP` | decimal | — | YES |
| 45 | `Rebate` | decimal | — | YES |
| 46 | `Net_Sales_After_Rebate_Calculate` | decimal | — | YES |
| 47 | `Margin` | decimal | — | YES |
| 48 | `Sales_Type_Group` | nvarchar | 30 | YES |
| 49 | `Aging_Color_Text` | nvarchar | 20 | YES |
| 50 | `Fashion_Grade_Text` | nvarchar | 400 | YES |
| 51 | `Product_Status_Text` | nvarchar | 100 | YES |
