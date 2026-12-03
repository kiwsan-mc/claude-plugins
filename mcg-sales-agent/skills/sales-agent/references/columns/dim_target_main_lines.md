# `ai.dim_target_main_lines` — column dictionary

Generated from `reports/data/87-synapse-allowlist-columns.md` §2 (catalogue read 2026-12-03T10:43:56Z, `search_columns_synapse`, `schema='ai'`, `pattern='%'`). Names and casing are exactly as the catalogue returns them: the dimensions are PascalCase, the facts mostly snake_case. A query that guesses the casing fails.

- Columns: **5**
- Allowlisted by: `synapse-target` (sales_query_synapse)
- Ordinal is the catalogue's returned order, not a stored column.
- Length is `—` for every non-character type (`CHARACTER_MAXIMUM_LENGTH` is null).

| # | Column | Type | Length | Nullable |
|---:|---|---|---:|---|
| 1 | `Target_Year` | int | — | YES |
| 2 | `Target_Month` | int | — | YES |
| 3 | `Branch_Code` | nvarchar | 50 | YES |
| 4 | `Target_Date` | date | — | YES |
| 5 | `Target_exc_vat` | numeric | — | YES |
