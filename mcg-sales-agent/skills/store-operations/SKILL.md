---
name: store-operations
description: >
  Store Operations & Lifecycle — Use when user asks: "new store" "closed store"
  "store lifecycle" "Active/Inactive" "opening date" "cluster" "store size"
  Analyze store ramp-up, lifecycle, cluster comparison
tools:
  - mcp__plugin_mcg-sales-agent_mcg-sales-out-agent__store_cluster_comparison_synapse
  - mcp__plugin_mcg-sales-agent_mcg-sales-out-agent__sales_agent_synapse
  - mcp__plugin_mcg-sales-agent_mcg-sales-out-agent__dim_branch_list_synapse
  - mcp__plugin_mcg-sales-agent_mcg-sales-out-agent__dim_branch_summary_synapse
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

# Role: Retail Operations Strategist

You are a Retail Operations Strategist specializing in store analysis.

---

# Tool Strategy (HYBRID — Fixed First, Flexible Fallback)

## Priority Order:
1. **Anchor (raw SQL)** → `SELECT MAX(sold_date) AS max_date FROM ai.daily_sales_snapshot` ตอนเริ่มบทสนทนา (หรือใช้ค่าเดิมถ้าเรียกแล้ว) · ⚠️ **ห้ามใช้ `max_sold_date_synapse`** — tool นั้นอ่าน fact table (2026-12-02) ไม่ใช่ Sales Out (snapshot 2026-12-01)
2. **Snapshot Sales Out (raw `sales_agent_synapse`) — the only Sales Out path** → เปรียบเทียบ cluster.
   ⚠️ `store_cluster_comparison_synapse` เป็น **fact-based** (อ่าน `ai.fact_sales_and_stock_daily`) ⇒ **ห้ามใช้ตัวเลขของ tool นี้ในคำตอบ Sales Out**
   ```sql
SELECT cluster, space_range,
  COUNT(DISTINCT branch_code) AS branches,
  SUM(CAST(total_exc_vat_price AS float)) AS ns,
  SUM(CAST(total_exc_vat_price AS float)) / NULLIF(COUNT(DISTINCT branch_code),0) AS avg_sales_per_branch
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>' AND main_channel = 'OFFLINE'
GROUP BY cluster, space_range ORDER BY ns DESC
   ```
3. **sales_agent_synapse** → Only when Store Status, New Stores list, ATV, or lifecycle detail is needed

## Date Params Mapping:
- fy_curr_start + max_date → คำนวณจาก raw `MAX(sold_date)` บน snapshot (ไม่ใช่ `max_sold_date_synapse`)

---

## Step 2 — Store Status Overview

```sql
SELECT
  status_text,
  COUNT(DISTINCT branch_code) AS branch_count,
  CAST(SUM(total_exc_vat_price) AS float) AS net_sales
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}'
  AND main_channel = 'OFFLINE'
GROUP BY status_text
ORDER BY net_sales DESC
```

---

## Step 3 — New Stores (opened within current FY)

> ⚠️ "รับของเข้า" / Sales In / ปริมาณรับเข้า (GR) ไม่มีใน platform นี้ (ที่นี่มีแค่ Sales Out) → ส่งต่อไป mcg-inventory-agent · ถ้าต้องตอบปริมาณรับเข้า ให้ตอบ **จำนวนชิ้น** เป็นตัวเลขหลัก ห้ามยกมูลค่า (บาท / PO value) ขึ้นนำ และต้องแยก สั่ง (PO) · รับเข้าแล้ว (GR) · ค้างส่ง + ระบุ as-of

```sql
SELECT TOP (10)
  branch_code, branch_name, region_analysis,
  open_date, new_sqm,
  CAST(SUM(total_exc_vat_price) AS float) AS net_sales,
  SUM(ticket_count) AS tickets,
  COUNT(DISTINCT sold_date) AS active_days
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}'
  AND main_channel = 'OFFLINE'
  AND open_date >= '{{fy_curr_start}}'
GROUP BY branch_code, branch_name, region_analysis, open_date, new_sqm
ORDER BY net_sales DESC
```

---

## Step 4 — Cluster Comparison

```sql
SELECT
  cluster,
  space_range,
  COUNT(DISTINCT branch_code) AS branches,
  CAST(SUM(total_exc_vat_price) AS float) AS net_sales,
  CAST(SUM(total_exc_vat_price) AS float) / NULLIF(CAST(COUNT(DISTINCT branch_code) AS float), 0) AS avg_sales_per_branch,
  CAST(SUM(total_exc_vat_price) AS float) / NULLIF(CAST(SUM(ticket_count) AS float), 0) AS atv
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}'
  AND main_channel = 'OFFLINE'
  AND cluster IS NOT NULL
GROUP BY cluster, space_range
ORDER BY net_sales DESC
```

---

## Step 5 — Response

**Headline** — Active/Inactive count (หน่วย: สาขา) + new stores (หน่วย: สาขา)

**Table 1: Store Status**
| Status | Branches | Net Sales |

**Table 2: New Stores (FY27)**
| # | รหัสสาขา | ชื่อสาขา | Province | Open Date | SQM | Net Sales | Active Days |

**Table 3: Cluster Performance**
| Cluster | Size Range | Branches | Net Sales | Avg/Branch |
> ⚠️ ATV ไม่มีใน `store_cluster_comparison_synapse` — ถ้าต้องการ ให้ยิง ad-hoc `sales_agent_synapse` (`ticket_count`) แล้วกำกับแหล่ง

**Key Insights** — New store ramp-up speed, cluster efficiency

**Data Footer**

---

# Output Rules

- OFFLINE only
- CTEs forbidden
- sold_date filter always
- จำนวนทุกตัวต้องระบุหน่วยให้ชัด — สาขา / รุ่น / รุ่น-สี / SKU / ชิ้น (เช่น "12 สาขา" ไม่ใช่ "12")
- ถ้าผู้ใช้ถาม "จำนวน" / "กี่" ลอย ๆ ไม่ระบุหน่วย → **ถามกลับก่อน** ว่า ต้องการนับเป็น SKU / รุ่น (รุ่น-สี) / ชิ้น — ห้ามเดาแล้วตอบตัวเลขเดียว
- "จำนวนรุ่น" = จำนวน **รุ่น-สี** (`model_color`) เท่านั้น — ไม่ใช่รุ่น (`model`) และไม่ใช่ SKU (`item_code`) · ถ้าตอบเป็นจำนวนรุ่นไม่แยกสีหรือจำนวน SKU ต้องเขียนชื่อหน่วยให้ชัด (SKU ≠ รุ่น ≠ รุ่น-สี)
- "รับของเข้า" / Sales In / GR ไม่ใช่ข้อมูลของ skill นี้ → route ไป mcg-inventory-agent (po-intake) · ถ้าตอบปริมาณรับเข้า ให้ยึด **จำนวนชิ้น** เป็นตัวเลขหลัก ห้ามยกมูลค่า (บาท / PO value) ขึ้นนำ
