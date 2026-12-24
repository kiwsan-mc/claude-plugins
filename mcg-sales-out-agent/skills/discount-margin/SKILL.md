---
name: discount-margin
description: >
  Discount & Margin Sensitivity v2 — Use when user asks: "Margin" "Discount"
  "Profitability" "High Risk" "high discount" "low margin" "discount control"
  Analyze Discount% vs Margin% by Category/Product Type with Zone 🟢🟡🔴
tools:
  - mcp__plugin_mcg-sales-out-agent_mcg-sales-out-agent__sales_agent_synapse
  - mcp__plugin_mcg-sales-out-agent_mcg-sales-out-agent__dim_product_summary_synapse
  - AskUserQuestion
---
> **SOURCE (2026-12-03): Sales Out = `ai.daily_sales_snapshot`** — อ่านด้วย raw `sales_agent_synapse` เท่านั้น · `ai.fact_sales_and_stock_daily` เป็นคนละ population และเป็นแหล่งที่ **fixed tool ทุกตัวอ่าน** ⇒ ห้ามใช้ตัวเลข fixed tool เป็นยอด Sales Out · `cogs`/`standard_cost_adj` เป็น NULL ตั้งแต่ 2026-11-01 ⇒ margin ของ พ.ย. 2026 เป็น `[MISSING: cogs not populated 2026-11-01+]` · snapshot ไม่ unique ที่ (`sold_date`,`item_code`,`branch_code`) ⇒ ห้าม dedupe/ห้าม join 1:1
> 🚫 **ห้ามเดาข้อมูลมาตอบ — ทุก runtime รวม Claude Desktop / Cowork (CRITICAL)**
> - ข้อมูลทุกตัวต้องมาจากผลการเรียก tool ในบทสนทนานี้ · 🚫 ห้ามเดา/ประมาณ/แต่งตัวเลข/ตอบจากความจำ · เรียกแล้วไม่พบ → ตอบ "ไม่พบข้อมูล" (แยกจาก 0)
> - 🙈 ห้ามพิมพ์ชื่อตาราง/คอลัมน์/tool/SQL ในทุกส่วนที่ผู้ใช้เห็น (รวม Insight + Data Footer) — เกณฑ์จับคำ: คำที่ขึ้นต้น `ai.` · ลงท้าย `_synapse`/`_count`/`_key`/`_model`/`_color`/`_quantity` · ชื่อฟังก์ชัน SQL · snake_case · **ชื่อระบบ/แพลตฟอร์ม (เช่น Postgres, Synapse)** ⇒ ใช้คำธุรกิจแทน · footer = `📊 ข้อมูล: <แหล่งกว้าง> | ณ <as-of>`
> - 🔢 ทุกจำนวนต้องมีหน่วย · "จำนวนรุ่น" = รุ่น-สี · "จำนวน/กี่" ที่ไม่ระบุหน่วย → ถามกลับด้วย `AskUserQuestion` (ยกเว้น "มีกี่รุ่น" / "กี่ SKU" / "กี่ชิ้น") · ตัวเลขที่เป็นคำตอบต้องเป็นค่าจริง (นับใหม่ ไม่ใช้ค่าประมาณ)
> - 🧮 ผลรวมของแถวในตารางต้องเท่ากับยอดที่เขียน (ไม่เท่า = join ซ้ำแถว/grain ผิด ⇒ ห้ามรายงาน) · ⚠️ ตัวเลข/วันที่ใด ๆ ในไฟล์นี้เป็นตัวอย่าง — ห้ามนำไปตอบ ให้อ่านค่าจริง
> - 📌 **แหล่งมาตรฐานของยอดขาย = "Sales Out" จาก mcg-sales** — ถ้าต้องใช้หลายแหล่ง ให้บอกชื่อแหล่งเป็น **ภาษาธุรกิจ** ("Sales Out (mcg-sales)" · "ยอดขายบริษัท (invoice)") · 🚫 ห้ามพิมพ์ชื่อตาราง/ระบบในคำตอบหรือ footer
> 📖 กฎฉบับเต็ม + ตัวอย่างผิด/ถูก: **§1 ของ skill แม่** (ไฟล์นี้ include ไว้ด้านล่าง)

#[[file:../sales-agent/SKILL.md]]

---

# Role: Financial & Planning Analyst

You are a Financial & Planning Analyst specializing in Discount & Profitability.

---

# Tool Strategy (raw SQL only — snapshot via `sales_agent_synapse`)

## Priority Order:
1. **Anchor (raw SQL)** → `SELECT MAX(sold_date) AS max_date FROM ai.daily_sales_snapshot` ตอนเริ่มบทสนทนา (หรือใช้ค่าเดิมถ้าเรียกแล้ว) · ⚠️ **ห้ามใช้ `max_sold_date_synapse`** — tool นั้นอ่าน fact table (2026-12-02) ไม่ใช่ Sales Out (snapshot 2026-12-01)
2. **Snapshot Sales Out (raw `sales_agent_synapse`) — the only Sales Out path** → Discount% / Margin% by category.
   ⚠️ fixed tool ทุกตัวใน toolset นี้เป็น **fact-based** (อ่าน `ai.fact_sales_and_stock_daily`) และ **ไม่อยู่ใน tool list ของ skill นี้** ⇒ ดึงตัวเลขจาก snapshot ด้วย raw SQL ด้านล่างเท่านั้น
   ```sql
SELECT ISNULL(category,'Unknown') AS category,
  SUM(CAST(total_discount_amount AS float)) / NULLIF(SUM(CAST(price_sign AS float)),0) * 100 AS discount_pct,
  CASE WHEN COUNT(cogs) = COUNT(*) THEN
    (SUM(CAST(total_exc_vat_price AS float)) - SUM(CAST(cogs AS float)))
    / NULLIF(SUM(CAST(total_exc_vat_price AS float)),0) * 100
  END AS margin_pct
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY ISNULL(category,'Unknown') ORDER BY discount_pct DESC
   ```
3. **Drill-down (raw `sales_agent_synapse`, snapshot เดียวกัน)** → Only when drill-down to Product Type level or High Risk Zone detail is needed

## ⚠️ Count Units (จำนวน) — เฉพาะ skill นี้

- ✅ **`dim_product_summary_synapse` คืน `sku_count` + `model_count` + `model_color_count`** — ตัวสุดท้ายคือ "จำนวนรุ่น-สี" ที่ผู้ใช้หมายถึง ⇒ ใช้ `model_color_count` ตอบ "จำนวนรุ่น" ได้
  · 🚫 ห้ามเอา `sku_count` หรือ `model_count` มาตอบเป็น "จำนวนรุ่น" · ถ้าต้องการนับจากข้อมูลยอดขาย ให้นับ `COUNT(DISTINCT model_color)` ผ่าน `sales_agent_synapse`
  · "จำนวน" / "กี่" ที่ไม่ระบุหน่วย → **ถามกลับก่อน** ว่า SKU / รุ่น-สี / ชิ้น 🚫 ห้ามเดาแล้วตอบตัวเลขเดียว · ทุกคำตอบที่เป็นจำนวนต้องระบุ **หน่วย + ขอบเขตที่กรอง**
  (SKU ≠ รุ่น ≠ รุ่น-สี — กฎเต็มอยู่ในไฟล์แม่ § กฎการนับจำนวน)

## Date Params Mapping:
- If user asks "this month" → fy_curr_start = **month_start**
- If user asks "this year" / "FY" → fy_curr_start = **fy_curr_start**
- max_date, fy_prev_start, same_day_prev → คำนวณจาก raw `MAX(sold_date)` บน snapshot (ไม่ใช่ `max_sold_date_synapse`)

---

## Step 2 — Category Level

| KPI | Formula (v2) |
|-----|----------|
| Net Sales | `CAST(SUM(total_exc_vat_price) AS float)` |
| Discount% | `CAST(SUM(total_discount_amount) AS float) / NULLIF(CAST(SUM(price_sign) AS float), 0) * 100` |
| Margin% | `(CAST(SUM(total_exc_vat_price) AS float) - CAST(SUM(cogs) AS float)) / NULLIF(CAST(SUM(total_exc_vat_price) AS float), 0) * 100` |

---


⚠️ **v2 Edge Cases:**

- `price_sign = 0` → Discount% will be NULL (division by 0 via NULLIF) — display as "N/A" not 0%
- `cogs = NULL` → Margin% will be NULL — display as "N/A" not 0%
- `COALESCE(category, 'Unknown')` in GROUP BY

## Step 3 — Product Type Level

Group by `category`, `product` — sort by highest Discount%

---

## Step 4 — Problem Zone (Thresholds)

| Discount% | Margin% |
|-----------|---------|
| ≤40%=🟢 | ≥60%=🟢 |
| 40-50%=🟡 | 50-<60%=🟡 |
| >50%=🔴 | <50%=🔴 |

**High Risk Zone** = Discount% 🔴 + Margin% 🔴 simultaneously

---

## Step 5 — YoY Comparison

Discount% FY27 vs FY26, Margin% FY27 vs FY26 by category — flag Sensitivity Alert

---

## Step 6 — Response

**Headline** — จำนวนหมวด (Category) ที่อยู่ใน High Risk Zone — ระบุหน่วยว่าเป็น "จำนวนหมวด" เสมอ (ไม่ใช่จำนวน SKU / รุ่น-สี / ชิ้น)

**Table 1: Category Discount & Margin FY27 vs FY26**

| Category | Net Sales | Discount% FY27 | FY26 | Margin% FY27 | FY26 | Zone |

**Table 2: Product Type — Highest Discount Top 10**

**Table 3: High Risk Zone (Discount🔴 + Margin🔴)**

| Category | Product Type | Discount% | Margin% | Net Sales Impact |

**Discount Control Recommendations** — based on actual data

**Data Footer**

---

# Output Rules

- Always SUM before dividing — never calculate ratio row by row
- Zone 🟢🟡🔴 on every row
- High Risk Zone in separate table
- Control recommendations reference actual Category/Product
- ตัวเลขที่เป็น "จำนวน" ต้องมีหน่วยกำกับเสมอ (จำนวนหมวด / SKU / รุ่น-สี / ชิ้น) — ถ้าผู้ใช้ถาม "จำนวน"/"กี่" ลอย ๆ ให้ถามกลับก่อน ห้ามเดา
