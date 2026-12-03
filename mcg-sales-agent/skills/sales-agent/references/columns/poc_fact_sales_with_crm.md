# `ai.poc_fact_sales_with_crm` — column dictionary

Generated from `reports/data/87-synapse-allowlist-columns.md` §2 (catalogue read 2026-12-03T10:43:56Z, `search_columns_synapse`, `schema='ai'`, `pattern='%'`). Names and casing are exactly as the catalogue returns them: the dimensions are PascalCase, the facts mostly snake_case. A query that guesses the casing fails.

- Columns: **71**
- Allowlisted by: `synapse-crm` (member_sales_agent_synapse)
- Ordinal is the catalogue's returned order, not a stored column.
- Length is `—` for every non-character type (`CHARACTER_MAXIMUM_LENGTH` is null).

| # | Column | Type | Length | Nullable |
|---:|---|---|---:|---|
| 1 | `Date_Key` | date | — | YES |
| 2 | `Day_Of_Week_Text` | nvarchar | 500 | YES |
| 3 | `FY_Year_Text` | varchar | 14 | YES |
| 4 | `Code` | nvarchar | 50 | YES |
| 5 | `Sales_Order_No` | nvarchar | 50 | YES |
| 6 | `Customer_Code` | nvarchar | 50 | YES |
| 7 | `crm_gender` | nvarchar | 4000 | YES |
| 8 | `Member_Active_Status` | bit | — | YES |
| 9 | `Generartion` | nvarchar | 4000 | YES |
| 10 | `Member_Tier` | nvarchar | 4000 | YES |
| 11 | `First_Name` | nvarchar | 4000 | YES |
| 12 | `Line_Uid` | nvarchar | 4000 | YES |
| 13 | `Register_Date` | date | — | YES |
| 14 | `Date_Of_Birth` | datetime2 | — | YES |
| 15 | `First_Sale_Date` | date | — | YES |
| 16 | `PC_FullName` | nvarchar | 500 | YES |
| 17 | `Sequence` | int | — | YES |
| 18 | `Sold_Date` | date | — | YES |
| 19 | `Article_Key` | nvarchar | 50 | YES |
| 20 | `Article_Model` | nvarchar | 50 | YES |
| 21 | `gender` | nvarchar | 4000 | YES |
| 22 | `product` | varchar | 22 | YES |
| 23 | `category` | nvarchar | 4000 | YES |
| 24 | `sub_brand_text` | nvarchar | 4000 | YES |
| 25 | `article_aging_color_text` | nvarchar | 4000 | YES |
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
| 40 | `Color` | nvarchar | 50 | YES |
| 41 | `Size` | nvarchar | 50 | YES |
| 42 | `Aging_Color_Text` | nvarchar | 20 | NO |
| 43 | `Branch_Code_Key` | nvarchar | 20 | YES |
| 44 | `custgrp_1_desc` | nvarchar | 4000 | YES |
| 45 | `custgrp3_desc` | nvarchar | 4000 | YES |
| 46 | `cust_group_name` | nvarchar | 4000 | YES |
| 47 | `custgrp4_desc` | nvarchar | 4000 | YES |
| 48 | `customer_group_s2_text` | nvarchar | 4000 | YES |
| 49 | `main_channel` | varchar | 7 | YES |
| 50 | `salesman` | nvarchar | 4000 | YES |
| 51 | `salesman_name` | nvarchar | 4000 | YES |
| 52 | `sales_manager` | nvarchar | 4000 | YES |
| 53 | `sales_manager_name` | nvarchar | 4000 | YES |
| 54 | `Province` | nvarchar | 4000 | YES |
| 55 | `regional` | nvarchar | 4000 | YES |
| 56 | `regional_text` | nvarchar | 4000 | YES |
| 57 | `Article_Text` | nvarchar | 150 | YES |
| 58 | `Quantity` | int | — | YES |
| 59 | `Discount_Code_Key` | nvarchar | 50 | YES |
| 60 | `Group_Bill_CRM` | int | — | NO |
| 61 | `Gross` | decimal | — | YES |
| 62 | `Price_After_Discount_Exclude_VAT` | decimal | — | YES |
| 63 | `Margin` | decimal | — | YES |
| 64 | `Sales_Type_Group` | nvarchar | 30 | YES |
| 65 | `Head_Count_Ticket` | int | — | YES |
| 66 | `Count_Sku_Ticket` | int | — | YES |
| 67 | `Count_Promotion_Ticket` | int | — | YES |
| 68 | `Sales_Type_Commission` | nvarchar | 150 | YES |
| 69 | `Aging_Color_Used` | nvarchar | 20 | YES |
| 70 | `Fashion_Grade_Text` | nvarchar | 400 | YES |
| 71 | `Product_Status_Text` | nvarchar | 100 | YES |
