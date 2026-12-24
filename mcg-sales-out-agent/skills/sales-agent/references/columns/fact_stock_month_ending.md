# `ai.fact_stock_month_ending` — column dictionary

Generated from `reports/data/87-synapse-allowlist-columns.md` §2 (catalogue read 2026-12-03T10:43:56Z, `search_columns_synapse`, `schema='ai'`, `pattern='%'`). Names and casing are exactly as the catalogue returns them: the dimensions are PascalCase, the facts mostly snake_case. A query that guesses the casing fails.

- Columns: **57**
- Allowlisted by: `synapse-inventory`
- Ordinal is the catalogue's returned order, not a stored column.
- Length is `—` for every non-character type (`CHARACTER_MAXIMUM_LENGTH` is null).

| # | Column | Type | Length | Nullable |
|---:|---|---|---:|---|
| 1 | `Stock_EOM_Date` | date | — | YES |
| 2 | `Day_Of_Week_Text` | nvarchar | 100 | YES |
| 3 | `FY_Year_Text` | nvarchar | 100 | YES |
| 4 | `Article_Key` | nvarchar | 100 | YES |
| 5 | `gender` | nvarchar | 100 | YES |
| 6 | `product` | varchar | 22 | YES |
| 7 | `category` | nvarchar | 100 | YES |
| 8 | `sub_brand_text` | nvarchar | 100 | YES |
| 9 | `aging_color_text` | nvarchar | 100 | YES |
| 10 | `shape_1_text` | nvarchar | 100 | YES |
| 11 | `shape_2_text` | nvarchar | 100 | YES |
| 12 | `shape_3_text` | nvarchar | 100 | YES |
| 13 | `product_group_text_2` | nvarchar | 100 | YES |
| 14 | `col_name` | nvarchar | 100 | YES |
| 15 | `col_tone` | nvarchar | 100 | YES |
| 16 | `design_text` | nvarchar | 100 | YES |
| 17 | `theme_text` | nvarchar | 100 | YES |
| 18 | `new_season_text` | nvarchar | 100 | YES |
| 19 | `new_season_yr` | int | — | YES |
| 20 | `asset_type` | nvarchar | 100 | YES |
| 21 | `asset_type_text` | nvarchar | 100 | YES |
| 22 | `New_Collection` | nvarchar | 100 | YES |
| 23 | `Collection_Group` | nvarchar | 100 | YES |
| 24 | `Branch_Code_Key` | nvarchar | 100 | YES |
| 25 | `custgrp_1_desc` | nvarchar | 100 | YES |
| 26 | `custgrp3_desc` | nvarchar | 100 | YES |
| 27 | `cust_group_name` | nvarchar | 100 | YES |
| 28 | `custgrp4_desc` | nvarchar | 100 | YES |
| 29 | `customer_group_s2_text` | nvarchar | 100 | YES |
| 30 | `main_channel` | varchar | 7 | YES |
| 31 | `salesman` | nvarchar | 100 | YES |
| 32 | `salesman_name` | nvarchar | 100 | YES |
| 33 | `sales_manager` | nvarchar | 100 | YES |
| 34 | `sales_manager_name` | nvarchar | 100 | YES |
| 35 | `Province` | nvarchar | 100 | YES |
| 36 | `regional` | nvarchar | 100 | YES |
| 37 | `regional_text` | nvarchar | 100 | YES |
| 38 | `Stock_Available_Quantity` | int | — | YES |
| 39 | `Stock_OnOrder_Quantity` | int | — | YES |
| 40 | `Stock_Quantity` | int | — | YES |
| 41 | `Stock_Amount` | decimal | — | YES |
| 42 | `Stock_Amount_Standard` | decimal | — | YES |
| 43 | `Intransit_Quantity` | int | — | YES |
| 44 | `Blocked_Quantity` | int | — | YES |
| 45 | `Storage_Location_Code` | nvarchar | 100 | YES |
| 46 | `Storage_Location_Text` | nvarchar | 100 | YES |
| 47 | `Stock_Aging_Color_Text` | nvarchar | 100 | NO |
| 48 | `Stock_Total_Quantity` | int | — | YES |
| 49 | `Stock_Total_Amount` | decimal | — | YES |
| 50 | `Stock_Total_Amount_Standard` | decimal | — | YES |
| 51 | `Stock_Total_Selling_Price` | decimal | — | YES |
| 52 | `Stock_Total_Tag_Price` | decimal | — | YES |
| 53 | `Branch_Code_Group` | nvarchar | 100 | YES |
| 54 | `Grade_Of_Product` | nvarchar | 100 | YES |
| 55 | `Fashion_Grade_Text` | nvarchar | 100 | YES |
| 56 | `Product_Status_Text` | nvarchar | 100 | YES |
| 57 | `Transit_OUT` | decimal | — | YES |
