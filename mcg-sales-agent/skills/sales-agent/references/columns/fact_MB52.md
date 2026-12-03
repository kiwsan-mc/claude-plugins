# `ai.fact_MB52` — column dictionary

Generated from `reports/data/87-synapse-allowlist-columns.md` §2 (catalogue read 2026-12-03T10:43:56Z, `search_columns_synapse`, `schema='ai'`, `pattern='%'`). Names and casing are exactly as the catalogue returns them: the dimensions are PascalCase, the facts mostly snake_case. A query that guesses the casing fails.

- Columns: **56**
- Allowlisted by: `synapse-inventory`
- Ordinal is the catalogue's returned order, not a stored column.
- Length is `—` for every non-character type (`CHARACTER_MAXIMUM_LENGTH` is null).

| # | Column | Type | Length | Nullable |
|---:|---|---|---:|---|
| 1 | `Stock_Date` | date | — | YES |
| 2 | `Day_Of_Week_Text` | nvarchar | 500 | YES |
| 3 | `FY_Year_Text` | varchar | 14 | YES |
| 4 | `Article_Key` | nvarchar | 100 | YES |
| 5 | `Article_Model_Color` | nvarchar | 100 | YES |
| 6 | `Article_Model` | nvarchar | 100 | YES |
| 7 | `gender` | nvarchar | 100 | YES |
| 8 | `product` | varchar | 100 | YES |
| 9 | `category` | nvarchar | 100 | YES |
| 10 | `shape_1_text` | nvarchar | 100 | YES |
| 11 | `shape_2_text` | nvarchar | 100 | YES |
| 12 | `shape_3_text` | nvarchar | 100 | YES |
| 13 | `product_group_text_2` | nvarchar | 100 | YES |
| 14 | `col_name` | nvarchar | 100 | YES |
| 15 | `col_tone` | nvarchar | 100 | YES |
| 16 | `design_text` | nvarchar | 100 | YES |
| 17 | `theme_text` | nvarchar | 100 | YES |
| 18 | `sub_brand_text` | nvarchar | 100 | YES |
| 19 | `new_season_text` | nvarchar | 100 | YES |
| 20 | `new_season_yr` | int | — | YES |
| 21 | `asset_type` | nvarchar | 100 | YES |
| 22 | `asset_type_text` | nvarchar | 100 | YES |
| 23 | `New_Collection` | nvarchar | 100 | YES |
| 24 | `Collection_Group` | nvarchar | 100 | YES |
| 25 | `Branch_Code_Key` | nvarchar | 100 | YES |
| 26 | `custgrp_1_desc` | nvarchar | 100 | YES |
| 27 | `cust_group_name` | nvarchar | 100 | YES |
| 28 | `custgrp3_desc` | nvarchar | 100 | YES |
| 29 | `custgrp4_desc` | nvarchar | 100 | YES |
| 30 | `customer_group_s2_text` | nvarchar | 100 | YES |
| 31 | `main_channel` | varchar | 100 | YES |
| 32 | `salesman` | nvarchar | 100 | YES |
| 33 | `salesman_name` | nvarchar | 100 | YES |
| 34 | `sales_manager` | nvarchar | 100 | YES |
| 35 | `sales_manager_name` | nvarchar | 100 | YES |
| 36 | `Province` | nvarchar | 100 | YES |
| 37 | `regional` | nvarchar | 100 | YES |
| 38 | `regional_text` | nvarchar | 100 | YES |
| 39 | `Stock_Available_Quantity` | int | — | YES |
| 40 | `Stock_OnOrder_Quantity` | int | — | YES |
| 41 | `Stock_Quantity` | int | — | YES |
| 42 | `Stock_Amount` | decimal | — | YES |
| 43 | `Stock_Amount_Standard` | decimal | — | YES |
| 44 | `Intransit_Quantity` | int | — | YES |
| 45 | `Blocked_Quantity` | int | — | YES |
| 46 | `Storage_Location_Code` | nvarchar | 100 | YES |
| 47 | `Storage_Location_Text` | nvarchar | 100 | YES |
| 48 | `Aging_Color_Text` | nvarchar | 100 | YES |
| 49 | `Stock_Total_Quantity` | int | — | YES |
| 50 | `Stock_Total_Amount` | decimal | — | YES |
| 51 | `Stock_Total_Amount_Standard` | decimal | — | YES |
| 52 | `Stock_Total_Selling_Price` | decimal | — | YES |
| 53 | `Stock_Total_Tag_Price` | decimal | — | YES |
| 54 | `Branch_Code_Group` | nvarchar | 100 | YES |
| 55 | `Grade_Of_Product` | nvarchar | 100 | YES |
| 56 | `Transit_OUT` | decimal | — | YES |
