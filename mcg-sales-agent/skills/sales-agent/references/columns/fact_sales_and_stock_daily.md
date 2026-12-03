# `ai.fact_sales_and_stock_daily` — column dictionary

Generated from `reports/data/87-synapse-allowlist-columns.md` §2 (catalogue read 2026-12-03T10:43:56Z, `search_columns_synapse`, `schema='ai'`, `pattern='%'`). Names and casing are exactly as the catalogue returns them: the dimensions are PascalCase, the facts mostly snake_case. A query that guesses the casing fails.

- Columns: **56**
- Allowlisted by: `synapse-sales` (sales_agent_synapse), `synapse-inventory` (inventory_query_synapse)
- Ordinal is the catalogue's returned order, not a stored column.
- Length is `—` for every non-character type (`CHARACTER_MAXIMUM_LENGTH` is null).

| # | Column | Type | Length | Nullable |
|---:|---|---|---:|---|
| 1 | `Date_Key` | date | — | YES |
| 2 | `Day_Of_Week_Text` | nvarchar | 500 | YES |
| 3 | `FY_Year_Text` | varchar | 14 | YES |
| 4 | `Article_Key` | nvarchar | 50 | YES |
| 5 | `gender` | nvarchar | 4000 | YES |
| 6 | `product` | varchar | 22 | YES |
| 7 | `category` | nvarchar | 4000 | YES |
| 8 | `sub_brand_text` | nvarchar | 4000 | YES |
| 9 | `aging_color_text` | nvarchar | 4000 | YES |
| 10 | `shape_1_text` | nvarchar | 4000 | YES |
| 11 | `shape_2_text` | nvarchar | 4000 | YES |
| 12 | `shape_3_text` | nvarchar | 4000 | YES |
| 13 | `product_group_text_2` | nvarchar | 4000 | YES |
| 14 | `col_name` | nvarchar | 4000 | YES |
| 15 | `col_tone` | nvarchar | 4000 | YES |
| 16 | `design_text` | nvarchar | 4000 | YES |
| 17 | `theme_text` | nvarchar | 4000 | YES |
| 18 | `new_season_text` | nvarchar | 4000 | YES |
| 19 | `new_season_yr` | int | — | YES |
| 20 | `asset_type` | nvarchar | 4000 | YES |
| 21 | `asset_type_text` | nvarchar | 4000 | YES |
| 22 | `New_Collection` | nvarchar | 4000 | YES |
| 23 | `Collection_Group` | nvarchar | 4000 | YES |
| 24 | `Branch_Code_Key` | nvarchar | 20 | YES |
| 25 | `custgrp_1_desc` | nvarchar | 4000 | YES |
| 26 | `custgrp3_desc` | nvarchar | 4000 | YES |
| 27 | `cust_group_name` | nvarchar | 4000 | YES |
| 28 | `custgrp4_desc` | nvarchar | 4000 | YES |
| 29 | `customer_group_s2_text` | nvarchar | 4000 | YES |
| 30 | `main_channel` | varchar | 7 | YES |
| 31 | `salesman` | nvarchar | 4000 | YES |
| 32 | `salesman_name` | nvarchar | 4000 | YES |
| 33 | `sales_manager` | nvarchar | 4000 | YES |
| 34 | `sales_manager_name` | nvarchar | 4000 | YES |
| 35 | `Province` | nvarchar | 4000 | YES |
| 36 | `regional` | nvarchar | 4000 | YES |
| 37 | `regional_text` | nvarchar | 4000 | YES |
| 38 | `Sales_Aging_Color_Text` | nvarchar | 20 | YES |
| 39 | `Total_Ticket` | int | — | YES |
| 40 | `Total_COGS` | decimal | — | YES |
| 41 | `Total_Quantity` | int | — | YES |
| 42 | `Stock_Available_Quantity` | int | — | YES |
| 43 | `Stock_OnOrder_Quantity` | int | — | YES |
| 44 | `Stock_Quantity` | int | — | YES |
| 45 | `Intransit_Quantity` | int | — | YES |
| 46 | `Blocked_Quantity` | int | — | YES |
| 47 | `Stock_Balance_Quantity` | int | — | YES |
| 48 | `Stock_Balance_Amount_Standard` | decimal | — | YES |
| 49 | `Stock_Balance_Selling_Price` | decimal | — | YES |
| 50 | `Created_Date` | datetime | — | YES |
| 51 | `Price_After_Discount_Exclude_VAT` | decimal | — | YES |
| 52 | `Total_Discount_Exclude_VAT` | decimal | — | YES |
| 53 | `Gross` | decimal | — | YES |
| 54 | `Margin` | decimal | — | YES |
| 55 | `Fashion_Grade_Text` | nvarchar | 400 | YES |
| 56 | `Product_Status_Text` | nvarchar | 100 | YES |
