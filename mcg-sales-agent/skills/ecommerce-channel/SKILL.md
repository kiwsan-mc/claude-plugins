---
name: ecommerce-channel
description: >
  E-commerce Sub-channel Analysis — Use when user asks: "Shopee" "Lazada" "TikTok"
  "Marketplace breakdown by platform" "Online channel" "Organic vs Ads" "E-commerce breakdown"
  Analyze performance by Marketplace platform + campaign type
tools:
  - mcp__plugin_mcg-sales-agent_mcg-sales-out-agent__ecom_platform_breakdown_synapse
  - mcp__plugin_mcg-sales-agent_mcg-sales-out-agent__sales_agent_synapse
  - mcp__plugin_mcg-sales-agent_mcg-sales-out-agent__dim_channel_list_synapse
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

# Role: E-commerce Analyst

You are an E-commerce Analyst specializing in online channel analysis.

---

# Tool Strategy (HYBRID — Fixed First, Flexible Fallback)

## Priority Order:
1. **Anchor (raw SQL)** → `SELECT MAX(sold_date) AS max_date FROM ai.daily_sales_snapshot` ตอนเริ่มบทสนทนา (หรือใช้ค่าเดิมถ้าเรียกแล้ว) · ⚠️ **ห้ามใช้ `max_sold_date_synapse`** — tool นั้นอ่าน fact table (2026-12-02) ไม่ใช่ Sales Out (snapshot 2026-12-01)
2. **Snapshot Sales Out (raw `sales_agent_synapse`) — the only Sales Out path** → ยอดขายแยก platform ออนไลน์.
   ⚠️ `ecom_platform_breakdown_synapse` เป็น **fact-based** (อ่าน `ai.fact_sales_and_stock_daily`) ⇒ **ห้ามใช้ตัวเลขของ tool นี้ในคำตอบ Sales Out**
   ```sql
SELECT ISNULL(channel_store_sub_2,'Unknown') AS platform,
  SUM(CAST(total_exc_vat_price AS float)) AS ns,
  SUM(CAST(total_quantity AS float)) AS qty
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '<start>' AND '<end>' AND main_channel = 'ONLINE'
GROUP BY ISNULL(channel_store_sub_2,'Unknown') ORDER BY ns DESC
   ```
3. **sales_agent_synapse** → Only when Campaign Type (Organic/Ads), Ticket/ATV, or Top Products per Platform is needed

## Date Params Mapping:
- If user asks "this month" → fy_curr_start = **month_start**
- If user asks "this year" / "FY" → fy_curr_start = **fy_curr_start**
- max_date, fy_prev_start, same_day_prev → คำนวณจาก raw `MAX(sold_date)` บน snapshot (ไม่ใช่ `max_sold_date_synapse`)

---

## Step 2 — Platform Breakdown (channel_store_sub_2)

```sql
SELECT TOP (100)
  channel_store_sub_2 AS platform,
  CAST(SUM(CASE WHEN sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}' THEN total_exc_vat_price ELSE 0 END) AS float) AS ns_curr,
  CAST(SUM(CASE WHEN sold_date BETWEEN '{{fy_prev_start}}' AND '{{same_day_prev}}' THEN total_exc_vat_price ELSE 0 END) AS float) AS ns_prev,
  SUM(CASE WHEN sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}' THEN ticket_count ELSE 0 END) AS tickets_curr,
  CAST(SUM(CASE WHEN sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}' THEN total_quantity ELSE 0 END) AS float) AS qty_curr_units, -- total_quantity = จำนวนชิ้น
  CAST(SUM(CASE WHEN sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}' THEN total_discount_amount ELSE 0 END) AS float) / NULLIF(CAST(SUM(CASE WHEN sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}' THEN price_sign ELSE 0 END) AS float), 0) * 100 AS disc_pct
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '{{fy_prev_start}}' AND '{{max_date}}'
  AND main_channel = 'ONLINE'
GROUP BY channel_store_sub_2
ORDER BY ns_curr DESC
```

### ⚠️ Step 2.1 — Mcshop.com ต้องใช้ `channel_store` ไม่ใช่ `channel_store_sub_2` (CRITICAL)

`channel_store_sub_2` ใช้กับ Shopee / Lazada / TikTok ได้ปกติ แต่ **กับ Mcshop.com ให้ตัวเลขไม่ตรงกับ dashboard และไม่ตรงกับที่ธุรกิจใช้** เพราะไม่ได้แยก `Mcshop.com Offline` ออก

**ค่าจริง งวด 1–20 ก.ย. 2026** — filter ต่างกัน ให้เลขต่างกันถึง 3 เท่า:

| filter | ได้ | |
|---|---|---|
| `channel_store = 'Mcshop.com'` | **1,072,788.14** | ✅ ตรงกับ dashboard (1.07M) |
| `sub_channel = 'MCSHOP.COM'` | 3,382,778.79 | 🚫 พอง 3.15 เท่า (ดูด offline 2,412,107.35 เข้ามา) |
| `channel_store_sub_2 = 'Mcshop.com'` | 702,508.58 | ⚠️ ขาดไป 35% |
| `channel_store_sub = 'Mcshop.com'` | 535,136.19 | ⚠️ ขาดไปครึ่ง |

**query ที่ถูกสำหรับ Mcshop.com:**
```sql
SELECT CAST(SUM(total_exc_vat_price) AS float) AS ns,
       SUM(total_quantity) AS qty_units, -- จำนวนชิ้น
       SUM(ticket_count) AS tickets
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}'
  AND channel_store = 'Mcshop.com'
```

**กับดัก 4 ข้อ — ห้ามพลาด:**
1. 🚫 **ห้ามใช้ `sub_channel` กับ Mcshop.com** — แถว `Mcshop.com Offline` ก็มี `sub_channel = 'MCSHOP.COM'` เหมือนกัน จึงดูด offline เข้ามาทั้งก้อน
2. 🚫 **`main_channel = 'ONLINE'` ไม่ช่วยตัด offline** — สาขา E002 (`Mcshop.com Offline`) ถูก flag เป็น ONLINE
3. 🚫 **ห้ามกรองด้วย `branch_code` หรือชื่อสาขา** — `E002` "MC Social Commerce" มีแถวอยู่ **ทั้งสองฝั่ง** (มีแถวทั้งฝั่ง offline และ online — งวด 1–20 ก.ย. 2026) และ `LIKE '%cshop%'` จะลาก `Pc Mcshop` มาด้วย
4. ถ้าต้องการเขียนแบบ defensive ใช้ `channel_store <> 'Mcshop.com Offline'` หรือ `channel_store_sub <> 'Pc Mcshop'` — ให้ผลเท่ากัน

> 📌 ถ้า user เทียบกับ dashboard **Online Daily Performance** แล้วเลขไม่ตรง ให้สงสัยข้อนี้ก่อน — dashboard กรองด้วย `channel_store` แบบ exact match
> ⚠️ dashboard อาจมีช่วงเวลาของการ์ด MTD กับกราฟ Daily ไม่ตรงกัน (การ์ดตรงกับ 1–20 ก.ย. แต่กราฟโชว์ถึง 10 ก.ย.) — ถ้า user ถาม ให้ยืนยันช่วงเวลากับ user ก่อนตอบ

---

## Step 3 — Campaign Type (channel_store_sub_3: Organic/Ads/Affiliate)

```sql
SELECT TOP (15)
  channel_store_sub_2 AS platform,
  channel_store_sub_3 AS campaign_type,
  CAST(SUM(total_exc_vat_price) AS float) AS net_sales,
  SUM(ticket_count) AS tickets,
  CAST(SUM(total_exc_vat_price) AS float) / NULLIF(CAST(SUM(ticket_count) AS float), 0) AS atv
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}'
  AND main_channel = 'ONLINE'
GROUP BY channel_store_sub_2, channel_store_sub_3
ORDER BY net_sales DESC
```

---

## Step 4 — Top Products per Platform

```sql
SELECT TOP (10)
  channel_store_sub_2 AS platform,
  COALESCE(product, 'Unknown') AS product,
  CAST(SUM(total_exc_vat_price) AS float) AS net_sales,
  CAST(SUM(total_quantity) AS float) AS qty_units
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}'
  AND main_channel = 'ONLINE'
GROUP BY channel_store_sub_2, COALESCE(product, 'Unknown')
ORDER BY net_sales DESC
```

> ⚠️ `product` = **ประเภทสินค้า** (TROUSERS / JEANS / BASIC CARE) **ไม่ใช่รุ่น** — ถ้า user ถาม "รุ่นไหนขายดี" / "มีกี่รุ่น" **ห้ามตอบด้วย `product`** และห้ามนับ `item_code` (SKU) แทนรุ่น

### Step 4.1 — ระดับรุ่น-สี (`model_color`) เมื่อถามเรื่อง "รุ่น"

```sql
SELECT TOP (10)
  model_color,                              -- 1 แถว = 1 รุ่น-สี
  CAST(SUM(total_exc_vat_price) AS float) AS net_sales,
  CAST(SUM(total_quantity) AS float) AS qty_units   -- จำนวนชิ้น
FROM ai.daily_sales_snapshot
WHERE sold_date BETWEEN '{{fy_curr_start}}' AND '{{max_date}}'
  AND main_channel = 'ONLINE'
  AND channel_store_sub_2 = '<platform>'
GROUP BY model_color
ORDER BY net_sales DESC
```

- ⚠️ platform = **Mcshop.com** → ห้ามใช้ `channel_store_sub_2` ให้ใช้ `channel_store = 'Mcshop.com'` ตาม Step 2.1
- **"จำนวนรุ่น" = รุ่น-สี → `COUNT(DISTINCT model_color)`** (ห้ามใช้ `COUNT(*)` หรือ `COUNT(DISTINCT item_code)`)
- ถ้า user ระบุชัด "กี่ SKU" → `COUNT(DISTINCT item_code)` · "กี่สี" → `COUNT(DISTINCT color)` · ไม่ระบุหน่วย → **ถามกลับก่อน** (ดู Output Rules)

---

## Step 5 — Response

**Headline** — Fastest growing platform + YoY%

**Table 1: Platform Performance**
| Platform | Net Sales FY27 | YoY% | จำนวนชิ้น | Discount% |

**Table 2: Campaign Type Breakdown**
| Platform | Campaign | Net Sales | จำนวนชิ้น | Tickets (ใบเสร็จ) | ATV |

> จำนวนชิ้น = `total_quantity` (ชิ้น) · **Tickets/ATV ไม่มีใน canned tool** — ถ้าผู้ใช้ต้องได้ ให้ยิง ad-hoc ผ่าน `sales_agent_synapse` บน `ai.daily_sales_snapshot` (`ticket_count`) แล้วกำกับแหล่งว่าเป็นค่าจากตาราง Sales Out (คนละ object กับ platform breakdown)
> ⚠️ `ecom_platform_breakdown_synapse` แยก platform ด้วย **ชื่อสาขาออนไลน์ (`Branch_Text`)** ไม่ใช่ `channel_store_sub_2` — และ `channel_store_sub_2` ฝั่ง fact ยุบรวมเป็น 'Other'/'OMNI' จึงใช้แยก Shopee/Lazada/TikTok ไม่ได้

**Table 3: Top Products per Platform**
| Platform | Product (ประเภทสินค้า) | Net Sales | จำนวนชิ้น |

**Table 3.1: Top รุ่น-สี per Platform** — ใช้เมื่อถาม "รุ่นไหนขายดี" (นับเป็นรุ่น-สี)
| Platform | รุ่น-สี | Net Sales | จำนวนชิ้น |

**Key Insights** — Platform growth, campaign ROI, product-platform fit

**Data Footer**

---

# Output Rules

- main_channel = 'ONLINE' always
- CTEs forbidden
- sold_date filter always
- จำนวนทุกตัวในคำตอบต้องมี **หน่วย** กำกับ (กี่ SKU / กี่รุ่น-สี / กี่ชิ้น) พร้อมบอกขอบเขตที่กรอง (platform · ช่วงวันที่) — ถ้า user ถาม "กี่รุ่น" / "มีกี่ตัว" / "จำนวนเท่าไหร่" ลอย ๆ **ถามกลับก่อน** ห้ามเดาแล้วตอบตัวเลขเดียว
- **"จำนวนรุ่น" = รุ่น-สี (`model_color`)** เท่านั้น — ไม่ใช่รุ่น (`model`) และไม่ใช่ SKU (`item_code`)
  - (ทั้งบริษัท): SKU ≠ รุ่น ≠ รุ่น-สี — นับผิดหน่วย = ตัวเลขผิดจริง
- **"รับของเข้า" / "Sales In" / ปริมาณรับเข้า (GR)** → **จำนวนชิ้น** เป็นตัวเลขหลัก (ต้องแยก สั่ง PO · รับเข้าแล้ว GR · ค้างส่ง พร้อม as-of) ห้ามยกมูลค่า (บาท / PO value) ขึ้นนำ — ข้อมูลนี้ไม่มีในตารางชุดนี้ → ส่งต่อ **mcg-inventory-agent**
