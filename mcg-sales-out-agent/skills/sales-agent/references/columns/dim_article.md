# `ai.dim_article` — column dictionary

Generated from `reports/data/87-synapse-allowlist-columns.md` §2 (catalogue read 2026-12-03T10:43:56Z, `search_columns_synapse`, `schema='ai'`, `pattern='%'`). Names and casing are exactly as the catalogue returns them: the dimensions are PascalCase, the facts mostly snake_case. A query that guesses the casing fails.

- Columns: **66**
- Allowlisted by: `synapse-sales`, `synapse-inventory`, `synapse-target`, `synapse-product`, `synapse-crm` (5)
- Ordinal is the catalogue's returned order, not a stored column.
- Length is `—` for every non-character type (`CHARACTER_MAXIMUM_LENGTH` is null).

| # | Column | Type | Length | Nullable |
|---:|---|---|---:|---|
| 1 | `Article_Key` | nvarchar | 100 | YES |
| 2 | `Article_Text` | nvarchar | 200 | YES |
| 3 | `Article_Type` | nvarchar | 20 | YES |
| 4 | `Article_Type_Text` | nvarchar | 100 | YES |
| 5 | `Article_Category_Text` | nvarchar | 100 | YES |
| 6 | `Brand_Text` | nvarchar | 100 | YES |
| 7 | `Fashion_Grade_Text` | nvarchar | 40 | YES |
| 8 | `Season_Code` | nvarchar | 20 | YES |
| 9 | `Season_Text` | nvarchar | 100 | YES |
| 10 | `Season_Year` | int | — | YES |
| 11 | `Level1_Merchandise_Category_Text` | nvarchar | 100 | YES |
| 12 | `Level2_Original_Band_Text` | nvarchar | 100 | YES |
| 13 | `Level3_Item_Category_Text` | nvarchar | 100 | YES |
| 14 | `Level4_Product_Text` | nvarchar | 200 | YES |
| 15 | `Level5_Merchandise_Category_Text` | nvarchar | 40 | YES |
| 16 | `Product_Group_Code` | nvarchar | 20 | YES |
| 17 | `Product_Group_Text` | nvarchar | 100 | YES |
| 18 | `Design_Text` | nvarchar | 100 | YES |
| 19 | `Theme_Text` | nvarchar | 100 | YES |
| 20 | `Gender_Text` | nvarchar | 40 | YES |
| 21 | `Aging_Color_Text` | nvarchar | 40 | YES |
| 22 | `Shape1_Text` | nvarchar | 100 | YES |
| 23 | `Shape2_Text` | nvarchar | 100 | YES |
| 24 | `Shape3_Text` | nvarchar | 100 | YES |
| 25 | `Product_Group2_Text` | nvarchar | 40 | YES |
| 26 | `Product_Status_Text` | nvarchar | 100 | YES |
| 27 | `Sales_Type_Text` | nvarchar | 100 | YES |
| 28 | `Color` | nvarchar | 20 | YES |
| 29 | `Size` | nvarchar | 20 | YES |
| 30 | `Tag_Price` | real | — | YES |
| 31 | `Selling_Price` | real | — | YES |
| 32 | `Standard_Cost_Internal` | real | — | YES |
| 33 | `Color_Name` | nvarchar | 100 | YES |
| 34 | `Product_Type_Text` | nvarchar | 40 | YES |
| 35 | `New_Season_Text` | nvarchar | 100 | YES |
| 36 | `New_Season_Year` | int | — | YES |
| 37 | `Moving_Cost` | real | — | YES |
| 38 | `Special_Condition_Text` | nvarchar | 40 | YES |
| 39 | `Asset_Type_Text` | nvarchar | 100 | YES |
| 40 | `SMPL` | nvarchar | 100 | YES |
| 41 | `Base_UOM` | nvarchar | 20 | YES |
| 42 | `Actual_On_Floor_Text` | nvarchar | 100 | YES |
| 43 | `Actual_On_Floor_Year` | int | — | YES |
| 44 | `Actual_GR_Date` | nvarchar | 40 | YES |
| 45 | `Standard_Cost_Adjust` | real | — | YES |
| 46 | `Family_Text` | nvarchar | 40 | YES |
| 47 | `Article_Model` | nvarchar | 40 | YES |
| 48 | `Article_Model_Color` | nvarchar | 40 | YES |
| 49 | `Start_Aging` | nvarchar | 40 | YES |
| 50 | `New_Collection` | nvarchar | 200 | YES |
| 51 | `BOI_Non_BOI_Text` | varchar | 40 | NO |
| 52 | `Product_Group_Analysis` | varchar | 40 | NO |
| 53 | `Sales_Type_Analysis` | varchar | 40 | NO |
| 54 | `Vendor_No` | nvarchar | 40 | YES |
| 55 | `Last_GR` | nvarchar | 40 | YES |
| 56 | `Vendor_Name` | nvarchar | 200 | YES |
| 57 | `Start_Aging_Count_Month` | int | — | NO |
| 58 | `Start_Aging_Count_Year` | varchar | 40 | NO |
| 59 | `Is_Transport` | varchar | 40 | NO |
| 60 | `Gender_Text_Used` | nvarchar | 40 | YES |
| 61 | `Aging_Color_Used` | nvarchar | 40 | YES |
| 62 | `Fashion_Grade_Text2` | nvarchar | 100 | YES |
| 63 | `Level4_Product_Text_Used` | varchar | 100 | NO |
| 64 | `Product_Owner` | nvarchar | 100 | YES |
| 65 | `Size_Running` | nvarchar | 20 | YES |
| 66 | `Collection_Group` | nvarchar | 200 | YES |
