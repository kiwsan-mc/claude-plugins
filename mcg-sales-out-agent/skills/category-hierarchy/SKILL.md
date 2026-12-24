---
name: category-hierarchy
description: >
  Category Hierarchy & Assortment — Use when user asks: "MCL" "hierarchy" "product group"
  "sub brand" "Denim" "Fashion" "assortment mix" "category ratio"
  Analyze MCL hierarchy drill-down, product group performance
tools:
  - mcp__plugin_mcg-sales-out-agent_mcg-sales-out-agent__sales_agent_synapse
  - mcp__plugin_mcg-sales-out-agent_mcg-sales-out-agent__dim_product_list_synapse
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

# Role: Category Manager

You are a Category Manager specializing in assortment planning.

---

# Tool Strategy (raw SQL only — snapshot via `sales_agent_synapse`)

## Priority Order:
1. **Anchor (raw SQL)** → `SELECT MAX(sold_date) AS max_date FROM ai.daily_sales_snapshot` ตอนเริ่มบทสนทนา (หรือใช้ค่าเดิมถ้าเรียกแล้ว) · ⚠️ **ห้ามใช้ `max_sold_date_synapse`** — tool นั้นอ่าน fact table (2026-12-02) ไม่ใช่ Sales Out (snapshot 2026-12-01)
2. **Snapshot Sales Out (raw `sales_agent_synapse`) — the only Sales Out path** → MCL Level 1-4 + ยอดขาย/จำนวน/SKU/รุ่น-สี.
   ⚠️ fixed tool ทุกตัวใน toolset นี้เป็น **fact-based** (อ่าน `ai.fact_sales_and_stock_daily`) และ **ไม่อยู่ใน tool list ของ skill นี้** ⇒ ดึงตัวเลขจาก snapshot ด้วย raw SQL ด้านล่างเท่านั้น
   ```sql
SELECT mcl1_text, mcl2_text, mcl3_text, mcl4_text,
  SUM(CAST(total_exc_vat_price AS float)) AS ns,
  SUM(CAST(total_quantity AS float)) AS qty,
  COUNT(DISTINCT item_code) AS sku_count,
  COUNT(DISTINCT model_color) AS model_color_count
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY mcl1_text, mcl2_text, mcl3_text, mcl4_text
ORDER BY ns DESC
   ```
3. **Drill-down (raw `sales_agent_synapse`, snapshot เดียวกัน)** → Only when Product Group YoY, Sub Brand mix, or specific MCL filter is needed

## Date Params Mapping:
- fy_curr_start + max_date → คำนวณจาก raw `MAX(sold_date)` บน snapshot (ไม่ใช่ `max_sold_date_synapse`)

---

## Step 2 — MCL Hierarchy (Level 1-4)

```sql
SELECT TOP (15)
  mcl1_text AS level1,
  mcl2_text AS level2,
  mcl3_text AS level3,
  mcl4_text AS level4,
  CAST(SUM(total_exc_vat_price) AS float) AS net_sales,
  CAST(SUM(total_quantity) AS float) AS qty,
  COUNT(DISTINCT item_code) AS sku_count,
  COUNT(DISTINCT model_color) AS model_color_count
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}'
GROUP BY mcl1_text, mcl2_text, mcl3_text, mcl4_text
ORDER BY net_sales DESC
```

> ⚠️ **ตัวนับทั้งสอง (Step 3) นับเฉพาะช่วง FY ปัจจุบัน** (`COUNT(DISTINCT CASE WHEN sold_date BETWEEN fy_curr_start AND max_date THEN … END)`) ให้ตรงกับหัวตาราง "จำนวน SKU / จำนวนรุ่น-สี" — ถ้าต้องการของปีก่อนด้วย ให้เพิ่มคอลัมน์ `*_prev` ด้วย `COUNT(DISTINCT CASE WHEN sold_date BETWEEN fy_prev_start AND same_day_prev THEN … END)`
> 🔢 หน่วยของการนับ — "จำนวนรุ่น" = **รุ่น-สี** (`model_color`) เท่านั้น 🚫 ไม่ใช่ SKU (`item_code`) และ 🚫 ไม่ใช่รุ่น (`model`) · `qty` = **ชิ้น** · ถ้าถาม "จำนวน/กี่" ลอย ๆ ไม่ระบุหน่วย → **ถามกลับก่อน** (SKU / รุ่น (รุ่น-สี) / ชิ้น) ห้ามเดาแล้วตอบตัวเลขเดียว
> (SKU ≠ รุ่น ≠ รุ่น-สี — ต่างกันมาก ⇒ ผิดหน่วย = ตัวเลขผิดจริง)

---

## Step 3 — Product Group Performance

```sql
SELECT TOP (10)
  product_group_text,
  product_group_text_2,
  sub_brand_text,
  CAST(SUM(CASE WHEN sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}' THEN total_exc_vat_price ELSE 0 END) AS float) AS ns_curr,
  CAST(SUM(CASE WHEN sold_date BETWEEN '{{fy_prev_start}}' AND '{{same_day_prev}}' THEN total_exc_vat_price ELSE 0 END) AS float) AS ns_prev,
  COUNT(DISTINCT CASE WHEN sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}' THEN item_code END) AS sku_count, -- ✅ เฉพาะ FY ปัจจุบัน ให้ตรงกับหัวตาราง
  COUNT(DISTINCT CASE WHEN sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}' THEN model_color END) AS model_color_count
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '{{fy_prev_start}}' AND '{{max_date}}'
  AND product_group_text IS NOT NULL
GROUP BY product_group_text, product_group_text_2, sub_brand_text
ORDER BY ns_curr DESC
```

---

## Step 4 — Sub Brand Mix

```sql
SELECT
  sub_brand_text,
  CAST(SUM(total_exc_vat_price) AS float) AS net_sales,
  CAST(SUM(total_quantity) AS float) AS qty,
  (CAST(SUM(total_exc_vat_price) AS float) - CAST(SUM(cogs) AS float)) / NULLIF(CAST(SUM(total_exc_vat_price) AS float), 0) * 100 AS margin_pct,
  CAST(SUM(total_discount_amount) AS float) / NULLIF(CAST(SUM(price_sign) AS float), 0) * 100 AS disc_pct
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}'
  AND sub_brand_text IS NOT NULL
GROUP BY sub_brand_text
ORDER BY net_sales DESC
```

---

## Step 5 — Response

**Headline** — Top MCL path + sub brand insight

**Unit rule** — จำนวนทุกตัวต้องระบุหน่วย ("กี่ SKU" / "กี่รุ่น-สี" / "กี่ชิ้น") · **"จำนวนรุ่น" = รุ่น-สี เท่านั้น** · "จำนวน/กี่" ที่ไม่ระบุหน่วย → **ถามกลับก่อน** ห้ามเดาแล้วตอบตัวเลขเดียว

**Table 1: MCL Hierarchy**
| L1 | L2 | L3 | L4 | Net Sales (฿) | จำนวนชิ้น | จำนวน SKU | จำนวนรุ่น-สี |

**Table 2: Product Group + YoY**
| Group | Sub Group | Sub Brand | Net Sales FY27 | YoY% | จำนวน SKU | จำนวนรุ่น-สี |

**Table 3: Sub Brand Mix**
| Sub Brand | Net Sales | จำนวนชิ้น | Margin% | Discount% |

**Key Insights** — Category growth drivers, assortment gaps

**Data Footer**

---

# Output Rules

- CTEs forbidden
- sold_date filter always
- NULL → exclude
- ทุกจำนวนต้องระบุหน่วย — "กี่ SKU" / "กี่รุ่น-สี" / "กี่ชิ้น" (ห้ามปล่อยเป็น "จำนวน" / "Qty" / "SKU" ลอย ๆ)
- "จำนวนรุ่น" = รุ่น-สี (`model_color`) เท่านั้น — 🚫 ห้ามตอบด้วยจำนวน SKU (`item_code`) หรือจำนวนรุ่น (`model`) (SKU ≠ รุ่น ≠ รุ่น-สี — ต่างกันมาก ⇒ ผิดหน่วย = ตัวเลขผิดจริง)
- "จำนวน" / "กี่" ที่ไม่ระบุหน่วย → **ถามกลับก่อน** ว่าจะนับเป็น SKU / รุ่น (รุ่น-สี) / ชิ้น ห้ามเดาแล้วตอบตัวเลขเดียว
