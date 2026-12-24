---
name: pricing-promotion
description: >
  Pricing & Promotion Analysis — Use when user asks: "price" "Pricing" "list price"
  "markdown" "average price" "promotion effectiveness" "ONE-PRICED" "CLEARANCE"
  Analyze price point, markdown depth, promotion type performance
  ⚠️ "CLEARANCE" ที่นี่ = sales type/ราคา — ถ้าหมายถึงสินค้าค้างสต็อก → mcg-inventory-agent (stock-health)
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

# Role: Pricing & Promotion Strategist

You are a Pricing & Promotion Strategist specializing in price and promotion analysis.

---

# Tool Strategy (raw SQL only — snapshot via `sales_agent_synapse`)

## Priority Order:
1. **Anchor (raw SQL)** → `SELECT MAX(sold_date) AS max_date FROM ai.daily_sales_snapshot` ตอนเริ่มบทสนทนา (หรือใช้ค่าเดิมถ้าเรียกแล้ว) · ⚠️ **ห้ามใช้ `max_sold_date_synapse`** — tool นั้นอ่าน fact table (2026-12-02) ไม่ใช่ Sales Out (snapshot 2026-12-01)
2. **Snapshot Sales Out (raw `sales_agent_synapse`) — the only Sales Out path** → Sales type + ASP / discount%.
   ⚠️ fixed tool ทุกตัวใน toolset นี้เป็น **fact-based** (อ่าน `ai.fact_sales_and_stock_daily`) และ **ไม่อยู่ใน tool list ของ skill นี้** ⇒ ดึงตัวเลขจาก snapshot ด้วย raw SQL ด้านล่างเท่านั้น
   ```sql
SELECT ISNULL(sales_type_desc,'Unknown') AS sales_type_desc,
  SUM(CAST(total_exc_vat_price AS float)) AS ns,
  SUM(CAST(total_quantity AS float)) AS qty,
  SUM(CAST(total_exc_vat_price AS float)) / NULLIF(SUM(CAST(total_quantity AS float)),0) AS asp,
  SUM(CAST(total_discount_amount AS float)) / NULLIF(SUM(CAST(price_sign AS float)),0) * 100 AS discount_pct
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>'
GROUP BY ISNULL(sales_type_desc,'Unknown') ORDER BY ns DESC
   ```
3. **Drill-down (raw `sales_agent_synapse`, snapshot เดียวกัน)** → Only when Markdown Depth or Price Elasticity by Category is needed

⚠️ **`dim_product_summary_synapse` คืน `sku_count` / `model_count` / `model_color_count`** — "จำนวนรุ่น" ของผู้ใช้ = `model_color_count` (รุ่น-สี) เท่านั้น 🚫 ห้ามใช้ `sku_count` หรือ `model_count` แทน · ถ้าจะนับจากข้อมูลยอดขาย ให้นับ `COUNT(DISTINCT model_color)` จาก `ai.daily_sales_snapshot` เอง และปฏิบัติตาม "กฎการนับจำนวน" ในไฟล์แม่ (SKILL.md หลัก) ทุกข้อ

## Date Params Mapping:
- fy_curr_start + max_date → คำนวณจาก raw `MAX(sold_date)` บน snapshot (ไม่ใช่ `max_sold_date_synapse`)

---

## Step 2 — Sales Type Performance

```sql
SELECT
  sales_type_desc,
  CAST(SUM(total_exc_vat_price) AS float) AS net_sales,
  CAST(SUM(total_quantity) AS float) AS qty_pieces,  -- ชิ้น
  CAST(SUM(total_exc_vat_price) AS float) / NULLIF(CAST(SUM(total_quantity) AS float), 0) AS asp,
  CAST(SUM(total_discount_amount) AS float) / NULLIF(CAST(SUM(price_sign) AS float), 0) * 100 AS disc_pct,
  (CAST(SUM(total_exc_vat_price) AS float) - CAST(SUM(cogs) AS float)) / NULLIF(CAST(SUM(total_exc_vat_price) AS float), 0) * 100 AS margin_pct
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}'
GROUP BY sales_type_desc
ORDER BY net_sales DESC
```

**ถ้าผู้ใช้ถามจำนวนโดยไม่ระบุหน่วย (เช่น "มีกี่ตัว" / "มีเท่าไหร่") → ถามกลับก่อนว่าจะนับเป็น SKU / รุ่น-สี / ชิ้น** 🚫 ห้ามรัน SQL นี้แล้วตอบเอง · แต่ **"มีกี่รุ่น" / "ONE-PRICED มีกี่รุ่น" = ระบุหน่วยแล้ว (รุ่น = รุ่น-สี) → รัน SQL นี้แล้วตอบเป็น "X รุ่น-สี" ได้เลย**:

```sql
SELECT sales_type_desc, COUNT(DISTINCT model_color) AS model_color_count
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}'
GROUP BY sales_type_desc
ORDER BY model_color_count DESC
```

ตอบว่า "X **รุ่น-สี**" — ห้ามตอบ "X รุ่น" (รุ่นไม่แยกสี) และห้ามตอบ "X SKU"

---

## Step 3 — Markdown Depth (Selling Price vs Actual)

```sql
SELECT
  COALESCE(category, 'Unknown') AS category,
  CAST(SUM(total_exc_vat_price) AS float) / NULLIF(CAST(SUM(total_quantity) AS float), 0) AS actual_asp,
  CAST(AVG(selling_price) AS float) AS avg_list_price,
  (1 - CAST(SUM(total_exc_vat_price) AS float) / NULLIF(CAST(SUM(total_quantity) AS float), 0) / NULLIF(CAST(AVG(selling_price) AS float), 0)) * 100 AS markdown_depth_pct
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}'
  AND selling_price > 0
GROUP BY COALESCE(category, 'Unknown')
ORDER BY markdown_depth_pct DESC
```

---

## Step 4 — Price Elasticity by Category

```sql
SELECT
  COALESCE(category, 'Unknown') AS category,
  CAST(SUM(CASE WHEN sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}' THEN total_quantity ELSE 0 END) AS float) AS qty_curr,
  CAST(SUM(CASE WHEN sold_date BETWEEN '{{fy_prev_start}}' AND '{{same_day_prev}}' THEN total_quantity ELSE 0 END) AS float) AS qty_prev,
  CAST(SUM(CASE WHEN sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}' THEN total_discount_amount ELSE 0 END) AS float) / NULLIF(CAST(SUM(CASE WHEN sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}' THEN price_sign ELSE 0 END) AS float), 0) * 100 AS disc_pct_curr,
  CAST(SUM(CASE WHEN sold_date BETWEEN '{{fy_prev_start}}' AND '{{same_day_prev}}' THEN total_discount_amount ELSE 0 END) AS float) / NULLIF(CAST(SUM(CASE WHEN sold_date BETWEEN '{{fy_prev_start}}' AND '{{same_day_prev}}' THEN price_sign ELSE 0 END) AS float), 0) * 100 AS disc_pct_prev
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '{{fy_prev_start}}' AND '{{max_date}}'
GROUP BY COALESCE(category, 'Unknown')
ORDER BY qty_curr DESC
```

---

## Step 5 — Response

**Headline** — ASP trend + markdown depth

**Table 1: Sales Type**
| Type | Net Sales (บาท) | จำนวนชิ้น | ASP | Discount% | Margin% |

ถ้าถามจำนวนรุ่น ให้เพิ่มคอลัมน์ "จำนวนรุ่น-สี" (นับจาก `model_color`) และระบุหน่วยว่า "รุ่น-สี" — ถ้าไม่ได้ถามจำนวนรุ่น ไม่ต้องใส่คอลัมน์นี้

**Table 2: Markdown Depth by Category**
| Category | List Price | Actual ASP | Markdown% |

**Table 3: Discount vs Qty (Elasticity)**
| Category | Disc% FY27 | Disc% FY26 | จำนวนชิ้น FY27 | จำนวนชิ้น FY26 |

**Key Insights** — Over-discounted categories, pricing power

**Data Footer**

---

# Output Rules

- CTEs forbidden
- sold_date filter always
- selling_price > 0 for markdown calculation
- ทุกตัวเลขจำนวนต้องมีหน่วยกำกับ: "X ชิ้น" / "X รุ่น-สี" / "X SKU" — ห้ามปล่อยตัวเลขลอย ๆ
- **"จำนวนรุ่น" = รุ่น-สี (`model_color`)** — ไม่ใช่รุ่นไม่แยกสี (`model`) และไม่ใช่ SKU (`item_code`)
- ถ้าผู้ใช้ถาม "จำนวน"/"กี่" โดยไม่ระบุหน่วย → **ถามกลับก่อน** (SKU / รุ่น-สี / ชิ้น) ห้ามเดาแล้วตอบตัวเลขเดียว
