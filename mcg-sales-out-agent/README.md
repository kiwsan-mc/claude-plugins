# MCG Sales Out Agent

MC Group Sales Out Analyst Agent plugin (Synapse) for Claude Code / Cowork.

ถามข้อมูลยอดขาย Retail/Fashion ด้วยภาษาธรรมชาติ (Thai/English) ผ่าน MCP tools ของ `mcg-sales-out-agent` (Microsoft Synapse) · **Sales Out = `ai.daily_sales_snapshot`** (132 คอลัมน์, เฉพาะแถวขาย, `MAX(sold_date)` 2026-12-01) · `ai.fact_sales_and_stock_daily` เป็นคนละ population (และเป็นแหล่งที่ fixed tool ทุกตัวอ่าน)

> 📌 **ศัพท์ MCG:** ยอดขาย = **"Sales Out"** (plugin นี้) · การสั่งซื้อเข้า/PO = **"Sales In"** → ใช้ `mcg-inventory-agent` (po-intake)

## Version

**v6.3.0** — ถอด fact-based fixed tool ออกจาก `tools:` ของทุก Sales Out skill
- **v6.3.0**: **ไม่มี fact-based tool ตัวไหนอยู่ใน `tools:` list ของ Sales Out skill อีกแล้ว** — ถอด `dashboard_kpi_overall_synapse` / `dashboard_by_channel_synapse` (`sales-dashboard`) และ fixed tool อีก 12 ตัวออกจาก skill ที่ประกาศมัน (`abc-analysis`, `category-hierarchy`, `channel-regional`, `discount-margin`, `ecommerce-channel`, `geo-deepdive`, `pricing-promotion`, `sales-dashboard`, `sales-sqm`, `sales-team`, `size-color`, `store-operations`, `vendor-analysis`) ⇒ **โมเดลเรียก fact-based tool ไม่ได้** เก็บ `sales_agent_synapse`, `dim_*_synapse` และ `AskUserQuestion` ไว้ครบ
- **v6.3.0**: `sales-dashboard` เขียนใหม่เป็น raw SQL ล้วนบน snapshot — anchor `MAX(sold_date)`, monthly (`DATEPART`), KPI ภาพรวม, main channel, region (join `ai.dim_branch.Regional_Text` ตาม QT-09), channel store `TOP (10)`, top products — ไม่มี `EXTRACT`, ไม่มี `LIMIT`, ใช้ `CAST(... AS float)` · body ของ sibling ที่เคยชี้ว่า "ใช้ fixed tool ตัวนั้น" เปลี่ยนเป็น "ดึงจาก snapshot ด้วย SQL ด้านล่าง"
- **v6.3.0**: guard เพิ่ม rule `fact-tool-in-tools-list` — fixture `old_tool_names.json` มี `fact_tools` (18 ชื่อ) และเทสต์บังคับให้ตรงกับแถว "No — fact" ของ `tool-table-map.md` ⇒ รายการหลุดจากเอกสารไม่ได้ · `SALES_OUT_FILES` เพิ่ม `sales-dashboard/SKILL.md` (SQL ของมันถูกสแกนด้วย) · เพิ่ม rule `extract-in-sales-out-sql` / `limit-in-sales-out-sql` · **43 เทสต์**
- **v6.3.0**: `tool-table-map.md` / `tool-name-map.md` / README ระบุชัดว่า fact-based tool **ไม่อยู่ใน Sales Out `tools:` list** (ชื่อบน server ยังมี แต่เรียกไม่ได้จาก plugin นี้)
- **v6.3.0**: ⚠️ **dashboard ที่ยังเห็น `max_sold_date` / `dashboard_kpi_overall` / `dashboard_by_channel` เป็นคนละ host** — มันอ่าน deployed copy / skill cache ของ `sales-agent` server เดิม **PR นี้ไม่แก้ host นั้น** ต้อง redeploy host เป็น commit นี้ (หรือใหม่กว่า) และล้าง cache · ระหว่างนี้ตัวเลข/ป้ายของ dashboard เป็น fact-table output ห้ามนำมาใช้เป็น Sales Out
- **v6.3.0**: ⚠️ **ไม่ได้ยิง query กับข้อมูลจริงในรอบนี้** — ตรวจด้วยการอ่านไฟล์, ชื่อคอลัมน์จาก `columns/daily_sales_snapshot.md`, และ guard/เทสต์เท่านั้น

**v6.2.0** — Sales Out ยืนยันเป็น snapshot + reference docs + source guard
- **v6.2.0**: **Sales Out = `ai.daily_sales_snapshot`** (TM, 2026-12-03) — 132 คอลัมน์, เฉพาะแถวขาย (ไม่มี stock-only rows ⇒ **ไม่ต้องใส่ selling-row filter**), `MAX(sold_date)` = **2026-12-01** (วัด 2026-12-03) · `ai.fact_sales_and_stock_daily` เป็น **คนละ population** และเป็นแหล่งที่ fixed tool ทุกตัวอ่าน ⇒ **ห้ามใช้ตัวเลข fixed tool เป็นยอด Sales Out**
- **v6.2.0**: **ต้นทุนขาดตั้งแต่ 2026-11-01** — `cogs` และ `standard_cost_adj` เป็น NULL 100% (มีค่าถึง 2026-10-31) ⇒ margin/กำไรของ พ.ย. 2026 เป็น `[MISSING: cogs not populated 2026-11-01+]` · **ห้ามตอบ 0 · ห้ามแทนด้วย fact table · ห้ามใช้ `Gross`** (snapshot ไม่มีคอลัมน์นี้)
- **v6.2.0**: **นิยามกำไร** — `gross = total_exc_vat_price − cogs` · `margin = gross / total_exc_vat_price` · `cogs` กับ `standard_cost_adj` เป็นคนละฐาน (36.58% vs 24.97% ของยอดขาย พ.ย. Postgres) ⇒ ห้ามสลับ/เฉลี่ย/บวกกัน
- **v6.2.0**: **row multiplicity** — snapshot ไม่ unique ที่ (`sold_date`, `item_code`, `branch_code`): 439,919 แถวบน 421,548 คีย์ (พ.ย. 2026) ⇒ **ห้าม dedupe และห้าม join 1:1** · ผลรวมมาจาก `SUM` บนทุกแถว
- **v6.2.0**: **anchor** — Sales Out ใช้ raw `SELECT MAX(sold_date)` บน snapshot · **`max_sold_date_synapse` เป็น fact (2026-12-02) — ห้ามใช้เป็น anchor** (ถอดออกจาก `tools:` ของ `sales-agent` แล้ว)
- **v6.2.0**: **ticket พร้อมใช้** — snapshot มี `ticket_count` (พ.ย. 2026: 327,039 ใบ) ⇒ ATV/UPT คำนวณด้วย raw SQL ได้ · fixed tool ไม่มี
- **v6.2.0**: เพิ่ม `skills/sales-agent/references/` — `data-context.md` (10 ตาราง · grain · freshness · boundary · do-not-combine) · `columns/` (10 ไฟล์, 728 แถว จาก report 87) · `query-templates.md` (21 template บน snapshot + ตารางแปลงคอลัมน์) · `tool-table-map.md` (29 fixed tools, ทำเครื่องหมาย fact-based) · `tool-name-map.md` (ชื่อ tool เดิม → ใหม่ จาก baseline `e275c01`)
- **v6.2.0**: **sibling skills 16 ตัว** — เพิ่ม source banner, เปลี่ยน anchor เป็น raw `MAX(sold_date)`, แทนขั้นตอนที่ใช้ fixed tool ด้วย snapshot SQL, และถอด `max_sold_date_synapse` ออกจาก `tools:` · member ที่เป็นรายคนยัง route ไป `mcg-crm-agent` · เป้า → `mcg-target-agent` · สต็อก/PO → `mcg-inventory-agent`
- **v6.2.0**: เพิ่ม `tool-name-guard/` — fixture `old_tool_names.json` จาก baseline `e275c01` + scanner + **30 เทสต์** · ตรวจชื่อ tool เดิม, ตรวจว่า Sales Out template ไม่มี fact table/คอลัมน์, และตรวจว่ามี cogs-NULL caveat
- **v6.2.0**: `describe_table_synapse` **มีอยู่แต่พัง** — ห้ามใส่ใน `tools:` และห้ามเรียก
- **v6.2.0**: ⚠️ **ยังไม่ได้ยิง query กับข้อมูลจริงในรอบนี้** — กฎ/template ตรวจด้วยการอ่านไฟล์ + การนับคอลัมน์จาก report 87 · ข้อเท็จจริงเรื่อง cogs/multiplicity อ้าง report 88 (วัด 2026-12-03)


**v6.1.1** — แก้ member gate ให้ตรงกับ AIW-APR-015 ที่ TM อนุมัติแล้ว
- **v6.1.1**: **สัดส่วน member vs non-member ระดับ aggregate อยู่ในขอบเขตที่อนุมัติ** — AIW-APR-015 §4 (TM approved 2026-12-02) ระบุ "member vs non-member share" เป็น purpose ที่อนุมัติ และ §8 ห้ามเฉพาะผลลัพธ์ **ระดับบุคคล** / การถอดรหัสลูกค้าเป็นชื่อ · v6.0.0–v6.1.0 เขียน gate ไว้เข้มเกินไป ("ห้ามสร้าง member split") ⇒ แก้ `member-analysis`, `member-by-branch`, `sales-dashboard`, และ §0 ของ `sales-agent` ให้ทำงานได้ตามขอบเขตจริง
- **v6.1.1**: ⚠️ **TM ยังไม่กำหนดขนาดกลุ่มขั้นต่ำ (aggregation threshold)** — AIW-APR-015 §5 บันทึกเป็น `[MISSING]` (คำแนะนำของ A08 ที่ยังไม่ถูกรับ) ⇒ skill บังคับให้รายงานระดับหยาบ ระบุการ aggregate และห้ามเซลล์ที่ชี้ตัวคนได้ · ถ้าคำถามบังคับให้แยกย่อยจนเสี่ยง ให้ถามกลับหรือรวมกลุ่ม
- **v6.1.1**: งาน CRM เชิงลึกรายคน (RFM/tier/ความถี่/ส่วนลดสมาชิก/return) ยัง route ไป **`mcg-crm-agent`** เหมือนเดิม — คนละตาราง (`ai.poc_fact_sales_with_crm`) และคนละขอบเขตสาขา
- **v6.1.1**: ยืนยันรายชื่อคอลัมน์กับ `reports/architecture/64-sales-schema-parity-target-spec.md` (132 คอลัมน์) — `salesman`/`sales_manager`/`head_sales`/`standard_cost_adj` มีจริง · เติมหมายเหตุ `[year]` (ชื่อฟังก์ชัน built-in) และ `open_date`/`closing_date` เป็น `datetime2`
- **v6.1.1**: ⚠️ **เอกสารสองฉบับขัดกัน** — `ai-gateway/docs/data-catalog.md` ยังเขียนว่า "ห้าม member/regional split จนกว่าจะบันทึก threshold" ซึ่งเข้มกว่าตัวอนุมัติ · ฉบับนี้ยึด **ตัวอนุมัติ (AIW-APR-015)** เป็นหลัก · A08/A01 ควรปรับถ้อยคำใน catalog ให้ตรงกัน

**v6.1.0** — เปลี่ยนชื่อ MCP server alias ของปลั๊กอินเป็น `mcg-sales-out-agent`
- **v6.1.0**: MCP server alias ของปลั๊กอินเปลี่ยนจาก `synapse-sales` → **`mcg-sales-out-agent`** (endpoint และ key เดิม ไม่เปลี่ยน) เพื่อให้แยกออกจาก server `synapse-sales` ของ `mcg-executive-agent` ได้ใน host config · tool prefix เปลี่ยนเป็น `mcp__plugin_mcg-sales-out-agent_mcg-sales-out-agent__*` · **ชื่อ tool ไม่เปลี่ยน** (`*_synapse` คงเดิม เช่น `sales_agent_synapse`, `max_sold_date_synapse`) · แหล่งข้อมูลยังเป็น **Synapse** (`ai.daily_sales_snapshot`) · SQL และ R1 member gate ไม่เปลี่ยน
- **v6.1.0**: answer-guard รู้จัก alias ใหม่ `mcg-sales-out-agent` และยังจับชื่อเดิม `synapse-sales` (ทั้งคู่เป็นชื่อภายในที่ห้ามหลุดในคำตอบ) — เทสต์ 20 เคสผ่าน
- **v6.1.0**: host config ต้อง rename MCP server key ของปลั๊กนี้เป็น `mcg-sales-out-agent` ก่อนใช้งาน มิฉะนั้น tool ทั้งหมดจะ resolve ไม่ได้

**v6.0.0** — ย้ายแหล่งข้อมูล Sales Out จาก Postgres → Synapse (`synapse-sales` — alias นี้ถูกเปลี่ยนชื่อเป็น `mcg-sales-out-agent` ใน v6.1.0)
- **v6.0.0**: เปลี่ยน MCP server ของปลั๊กอินจาก `mcg-toolbox-pg` → **`synapse-sales`** (ภายหลังเปลี่ยนชื่อเป็น `mcg-sales-out-agent` ใน v6.1.0) · ทุก tool เปลี่ยนชื่อเป็นชุด `*_synapse` · ตาราง `mcg_aiplatform_sales` → **`ai.daily_sales_snapshot`** (schema `ai`) · SQL ทั้ง plugin เปลี่ยนเป็น **T-SQL** (`TOP (N)` ไม่ใช่ `LIMIT` · `CAST(x AS float)` ไม่ใช่ `::float` · `COUNT(DISTINCT CASE WHEN … END)` ไม่ใช่ `FILTER (WHERE …)` · `DATEFROMPARTS`/`EOMONTH` ไม่ใช่ `DATE_TRUNC`/`INTERVAL`) · `pg_describe_table`/`pg_list_tables` → `retail_sales_schema_cheatsheet_synapse` + `search_columns_synapse` (`describe_table_synapse` **พัง ห้ามใช้**)
- **v6.0.0**: ⚠️ **ถอด `sales_out_vs_target_base` ออกจาก plugin** — ชุด `retail_sales_synapse_tools` ไม่มี tool เทียบเป้า (ช่องว่างที่ตั้งใจ ไม่ใช่ของที่หาย) · งานเทียบเป้าส่งต่อ **`mcg-target-agent`** (`sales_target_vs_actual_synapse`)
- **v6.0.0**: ⚠️ **`member_vs_nonmember` ไม่มีคู่บน Synapse** — เขียนเป็น ad-hoc T-SQL บน `ai.daily_sales_snapshot` และ **ติด governance gate**: ตารางนี้เป็น Restricted และ k-anonymity threshold ของ AIW-APR-015 ยังไม่ถูกบันทึก ⇒ ห้ามสร้าง member/regional split จากตารางนี้จนกว่า gate จะเปิด · ทางที่อนุญาตคือ **`mcg-crm-agent`** (`member_*_synapse` บน `ai.poc_fact_sales_with_crm`)
- **v6.0.0**: **ข้อจำกัดของข้อมูลชุดใหม่** — COGS ต่างจากฝั่ง Postgres เดิม **~0.586%**, จำนวนแถวไม่เท่ากัน, วันล่าสุดเป็น **ค่าชั่วคราว (provisional)**, คอลัมน์เงิน/ปริมาณเป็น `float` แบบประมาณ ⇒ **ห้ามอ้างการกระทบยอดถึงระดับสตางค์** · `fy_year` เป็น `bigint` (ใส่ `2027` ไม่ต้อง quote) · **ไม่มีคอลัมน์ `id`**
- **v6.0.0**: canned tool ของ Synapse ส่วนใหญ่ (dashboard, regional, top_salesmen, ecom, geo, store_cluster) อ่านจาก `ai.fact_sales_and_stock_daily` ซึ่ง **ไม่มีคีย์ใบเสร็จ** ⇒ **ไม่มี Ticket/ATV** · KPI เหล่านั้นต้องยิง ad-hoc ผ่าน `sales_agent_synapse` บนตาราง Sales Out
- **v6.0.0**: answer-guard เพิ่มกฎที่ 7 (ชื่อตาราง/object) และรู้จัก `synapse-sales` / tool ชุด `*_synapse` — เทสต์ 20 เคสผ่าน

**v5.24.1** — answer-guard รู้จัก tool CRM ใหม่
- **v5.24.1**: เพิ่ม `member_lifecycle_synapse` / `member_basket_synapse` / `member_promotion_synapse` ในรายการ tool ที่ห้ามหลุดในคำตอบ (ถึงแม้กฎ suffix `_synapse` จะจับอยู่แล้ว)

**v5.24.0** — `collection-sales`: บันไดค้นชื่อ collection + เกณฑ์ตัดสิน "ขายดีไหม" ของ collection
- **v5.24.0**: เคสจริงจากแชท Cowork — ผู้ใช้พิมพ์ **"collection MT ขายดีมั้ย"** แล้วได้คำตอบว่า *"ไม่พบ collection ชื่อ 'MT' ในข้อมูลครับ … ชื่อเต็มของ 'MT' คืออะไร"* ⇒ **ทางตัน 2 ชั้น**: (1) skill สั่งให้ "แสดงรายชื่อ collection ที่ใกล้เคียงให้เลือก" แต่ไม่ได้กำหนดวิธี ⇒ โมเดลยิงค้นครั้งเดียว ได้ 0 แล้วขอชื่อเต็มจากผู้ใช้ (2) คำสั้นอย่าง "MT" **ตัดให้สั้นลงอีกไม่ได้** ⇒ fallback ที่เขียนไว้ใช้ไม่ได้จริง
- **v5.24.0**: §2-1a เปลี่ยนจาก "ค้น `LIKE` ครั้งเดียว" เป็น **บันได 4 ขั้นที่ต้องไต่ให้ครบก่อนพูดว่า "ไม่พบ"** — ชื่อตรงเป๊ะ → ขึ้นต้นด้วยคำค้น → คำค้นเป็นคำเต็ม → มีคำค้นที่ไหนก็ได้ (จำกัด 20 ชื่อ) · หยุดที่ขั้นแรกที่เจอ ห้ามรวมขั้น · ขั้น 4 เรียงคำที่ขึ้นต้นคำก่อนแล้วชื่อสั้นก่อน แสดง 10 ชื่อแรกแล้วถาม · 🚫 ห้ามใช้ fuzzy/trigram/levenshtein (ส่วนขยายเหล่านี้อาจไม่มีในระบบ)
- **v5.24.0**: แก้กฎตัดคำค้นที่ทำให้เคสจริงยังพัง — ฉบับแรกเขียนว่า "คำค้นหลายคำ → เหลือคำที่ยาวที่สุด" ซึ่งกับ **"collection MT ขายดีมั้ย"** จะเหลือ "ขายดีมั้ย" ⇒ ไม่เคยค้น "MT" เลย และไปตอบว่าไต่ครบ 4 ขั้นแล้ว · ตอนนี้ **ตัดคำสั่ง/คำถามออกแล้วไต่บันไดให้ทุกคำที่เหลือ (≥2 ตัวอักษร) และเก็บผลของทุกคำ** — ไม่เลือกคำใดคำหนึ่ง · เว้นแต่ทั้งวลีที่เรียงติดกันจะ resolve ได้ ⇒ ใช้วลีนั้นแล้วหยุด ไม่ไล่ต่อทีละคำ · คำถามเปรียบเทียบ ("MT เทียบ ALANLERT") ต้อง resolve **ทั้งสองชื่อ** ไม่ทิ้งชื่อใด · กฎคำสั้น ≤3 วัดที่ **token รายคำ** ไม่ใช่ทั้งประโยค · บังคับ `UPPER()` ทุกขั้น (ไม่พึ่ง collation) และกำหนด `ESCAPE` สำหรับคำค้นที่มี `_ % [`
- **v5.24.0**: ปิดรูของกฎตัดคำที่ยังเหลือ — (1) **คำฟังก์ชันอังกฤษ** (`in` `the` `of` `for` `and` `or` `on` `at` `to` `from` `my` `me` `show` `tell`) ไม่ถูกตัด ⇒ "MT collection sales performance in the last 3 months" ค้นคำว่า `in` แล้วขั้น 4 จับได้แทบทุกชื่อจนต้องถาม ทั้งที่ `MT` ชัดแล้ว ⇒ เพิ่มคำเหล่านี้เข้า list ตัด พร้อมกฎโครงสร้าง **token ละติน ≤3 ตัวอักษรใช้ได้แค่ขั้น 1–3 ห้ามใช้ขั้น 4** (2) **เหลือ 0 คำ** (เช่น "collection" · "drop" · "collection sales performance") เดิมไม่มีขั้นถัดไป แล้วไปยิงคำค้นว่างซึ่งคืนชื่ออะไรก็ได้มาเป็นตัวเลือก ⇒ ระบุชัด **ห้ามยิงคำค้นว่าง ให้ไปทางออกสุดท้าย (รายชื่อ collection ทั้งหมด) แล้วถามทันที** (3) การตัดคำลบคำที่เป็นส่วนของชื่อจริงได้ ("collection CAPSULE 01" → เหลือ `01` · "collection SALES 2026" → เหลือ `2026`) ⇒ **ถ้า 0 ทุกคำและมีคำที่ถูกตัดออกซึ่งเป็นคำที่ชื่อ collection มีได้ ให้ลองซ้ำหนึ่งครั้งโดยใส่คำนั้นกลับเป็นคำค้น** · เพิ่มการตัด suffix คำถามสำหรับคำไทยที่ไม่เว้นวรรค ("ใหม่ขายดีไหม" → `ใหม่` · "MTขายดีไหม" → `MT`) · และบังคับให้ **บันทึกว่าผู้ใช้ขอเปรียบเทียบไหมและ N เดือนเท่าไหร่ก่อนตัด** เพราะการตัดทำให้ข้อมูลนั้นหาย
- **v5.24.0**: เกณฑ์ 2 ของ §4.1 เดิม **นับรุ่น-สีที่ขายได้ทั้งบริษัท** เพราะตัวนับไม่มีเงื่อนไขกรอง ⇒ "% รุ่น-สีที่ขายได้" เกิน 100 ได้หลายเท่า · ตอนนี้นับด้วยเงื่อนไข `CASE WHEN … IN (…)` และมีบรรทัดเตือนกำกับใต้คำสั่ง
- **v5.24.0**: แก้ข้อขัดแย้งเรื่องแพลตฟอร์ม — เกณฑ์ 2 ต้องใช้ **จำนวนนับ** รุ่น-สีจากฝั่งข้อมูลสินค้าเป็นตัวส่วน ซึ่งขัดกับกฎ "ห้าม join/เทียบข้ามแพลตฟอร์ม" ⇒ ระบุเป็น **ข้อยกเว้นเดียวที่อนุญาต** (นับ ไม่ใช่ตัวเลขยอดขาย) ทั้งใน §4.1 และ §8
- **v5.24.0**: การจำแนก "คำนี้เป็นแบรนด์ไหม" ย้ายมาอยู่ **ฝั่งยอดขาย** และจับคู่แบบ **ตรงเป๊ะหรือขึ้นต้นเท่านั้น** — ของเดิมใช้ `%…%` ฝั่งข้อมูลสินค้า ซึ่งคำ 2 ตัวอักษรจะจับได้แทบทุกอย่างแล้วสรุปเป็น "เป็นแบรนด์" (ข้อความที่แต่งขึ้น) · เจอหลายค่า ⇒ ยก 3 ค่าแรกให้ผู้ใช้เลือก ไม่สรุปเอง · ไม่เจอทั้งแบรนด์และชื่อรุ่น ⇒ ตรวจประเภทสินค้าเป็นข้อสุดท้ายแล้วจึงสรุปว่าไม่พบ · ลบชื่อคอลัมน์แบรนด์ตัวเก่าที่ไม่ตรงกับเอกสารของปลั๊กอินออก
- **v5.24.0**: ทางออกสุดท้ายทำได้จริงแล้ว — ถามกลับด้วย `AskUserQuestion` หรือ **ข้อความ 2–4 ตัวเลือก** เมื่อ runtime ไม่มี tool นั้น (ตาม §12.1 ของ skill แม่) และมีคำสั่งดึงรายชื่อ collection ทั้งหมด (ไม่มีเงื่อนไขคำค้น) · ถ้า schema cheatsheet ไม่คืนคอลัมน์ที่ไฟล์นี้อ้าง **ห้ามใช้คอลัมน์ที่ชื่อใกล้เคียงแทน** (นั่นคือการเดา) ให้ยืนยันกับเครื่องมือ describe หรือส่งงานให้ `mcg-product-agent` หรือเข้า fallback §5 — ทุกทางยังต้องจบด้วยตัวเลือก 2–4 ข้อจากของจริง
- **v5.24.0**: เพิ่ม **การจำแนกข้ามมิติก่อนสรุปว่าไม่พบ** — คำค้นเดียวกันถูกทดสอบกับ **แบรนด์** · **ประเภทสินค้า** · **ชื่อรุ่น** · เจอแบรนด์ ⇒ บอกว่าเป็นแบรนด์ ไม่ใช่ collection แล้วเสนอทางแบรนด์ (ไม่ตอบเงียบ ๆ เป็นยอดของ collection) · เจอประเภทสินค้า ⇒ ส่ง `category-hierarchy` ตาม §6 · ไม่เจอที่ไหนเลย ⇒ ต้องบอกว่าค้นครบทุกขั้นที่อนุญาตและตรวจ 3 มิติแล้ว
- **v5.24.0**: เพิ่ม **กฎห้ามตอบทางตัน** — ทุกคำตอบที่ resolve ได้ไม่ถึง 1 collection ต้องมีตัวเลือก 2–4 ข้อผ่าน `AskUserQuestion` (หรือข้อความ 2–4 ตัวเลือกเมื่อ runtime ไม่มี tool นั้น) ที่สร้างจาก **ชื่อจริงที่ไต่บันไดคืนมา** (ห้ามยกชื่อสมมติมาเป็นตัวเลือก) พร้อม **กฎคำสั้น ≤3 ตัวอักษร** (ห้ามตัดคำ ห้ามเทียบคล้ายคำ ต้องคืนรายชื่อผู้สมัครเสมอ)
- **v5.24.0**: เพิ่ม **§4.1 เกณฑ์ตัดสิน "ขายดีไหม/ขายดีมั้ย" ของ collection** — §12.1 ของ skill แม่กำหนดเกณฑ์ไว้เฉพาะ **ระดับสาขา** (อันดับ · ยอดต่อ ตร.ม. · YoY · เป้า) ⇒ collection ไม่มีเกณฑ์ใช้ ตอนนี้ใช้ 4 เกณฑ์ที่ใช้ **ตัวเลขยอดขายจาก Sales Out ฝั่งเดียว** (เกณฑ์ % รุ่น-สีที่ขายได้ ใช้ **จำนวนนับ** รุ่น-สีจากฝั่งข้อมูลสินค้าเป็นตัวส่วน — เป็นการนับ ไม่ใช่ตัวเลขยอดขาย) (ยอดต่อรุ่น-สีเทียบค่าเฉลี่ยบริษัท · % รุ่น-สีที่ขายได้ · ช่วงก่อนหน้ายาวเท่ากัน · สัดส่วนต่อบริษัท) เลือกอย่างน้อย 2 แล้วปิดท้ายด้วย "เกณฑ์ที่ใช้: …" · เป้ายังไม่มีในระบบนี้ → `mcg-target-agent`
- **v5.24.0**: eval เพิ่ม 5 เคสของตระกูลนี้ (positive) — ตรวจแล้วไม่ซ้ำกับเคสเดิมในไฟล์ และไม่มีวลีใดเป็น positive ของสกิลอื่นในปลั๊กอิน
- **v5.24.0**: ⚠️ **ยังไม่ได้วัดกับข้อมูลจริง** — กฎทั้งหมดนี้เขียนและตรวจด้วยการอ่านไฟล์ (static) เท่านั้น รอบนี้ไม่มีเครื่องมือฐานข้อมูลให้เรียก ⇒ **ยังไม่มีหลักฐานว่าบันไดคืนชื่ออะไรจริงสำหรับ "MT"** และยังไม่ได้วัดว่าเกณฑ์ทั้ง 4 ตอบได้ครบทุกเคสของ collection จริง

**v5.23.0** — เพิ่ม skill `collection-sales` (ยอดขายของ collection ที่ระบุชื่อ)
- **v5.23.0**: เพิ่ม `skills/collection-sales/` — ตอบ "ยอดขาย collection <ชื่อ>" (คอลแลป/แคปซูล เช่น `MC X ALANLERT M08_FY27`) รายเดือน/ช่องทาง/สาขา/รุ่น-สี พร้อม eval ชุด trigger
- **v5.23.0**: skill นี้เป็น **skill ข้ามแหล่งตัวแรกของปลั๊กอิน** — ชื่อ collection อยู่ใน**ข้อมูลสินค้า** แต่ยอดขายอยู่ใน **Sales Out** ⇒ บังคับลำดับ **resolve รายชื่อรุ่น-สี ก่อน แล้วค่อยกรองยอดขาย** (ยอดขายไม่มีชื่อ collection ให้กรอง)
- **v5.23.0**: บันทึกกับดักที่วัดจริง (2026-10-16) — คอลัมน์กลุ่ม collection ในข้อมูลยอดขาย (`collection_group`) **ใช้แทนชื่อ collection ไม่ได้**: collection เดียวกระจายอยู่ 4 กลุ่ม และไม่มีกลุ่มไหนครอบทั้งหมด ⇒ ต้องกรองด้วยรายชื่อรุ่น-สีเท่านั้น · พร้อม fallback §5 เมื่อฝั่งข้อมูลสินค้าเรียกไม่ได้ (ให้ผู้ใช้ส่งรุ่น-สีมาเอง หรือใช้กลุ่มเป็นค่าประมาณพร้อมกำกับ)
- **v5.23.0**: เพิ่ม **เกณฑ์กันการรับงานผิด** (§6) — คำถาม **"ประเภทสินค้า"** (เช่น "ยอดขายน้ำหอม 3 เดือนล่าสุด") **ไม่ใช่ collection** ห้ามรับมาทำ เกณฑ์คือ *ถ้าคำนั้นมีอยู่ในคอลัมน์ประเภทสินค้า ⇒ ส่งไป `category-hierarchy`* · หลักฐานที่วัดจริง: "น้ำหอม" เป็นได้ทั้งประเภทสินค้า (฿19.28M / 3 เดือน) และคำในชื่อ collection (รวมกันแค่ 3 รุ่น-สี) ⇒ รับผิดแล้วได้คำตอบเกือบว่างโดยไม่มี error · eval เพิ่มเคสประเภทสินค้าเป็นฝั่ง `should_trigger: false`

**v5.22.2** — บังคับให้ตารางจัดอันดับเรียงจริง + รูปคำตอบตรงกับที่ถาม
- **v5.22.2**: ผลทดสอบจริงใน Claude Desktop (2026-10-05) พบว่า **ตารางที่ขึ้นต้นว่า "Top 10 ... สูงสุด" เรียงไม่จริง 2 ใน 3 คำตอบ** — ฉบับหนึ่งเรียง 95.1 → 90.6 → 98.1 และสรุปท้ายว่า top 3 คือ 98.1/97.1/95.1 ซึ่งขัดกับตารางตัวเอง ⇒ เพิ่มกฎ: **คอลัมน์อันดับต้องตรงกับลำดับในตาราง ทิศทางต้องตรงกับคำถาม และก่อนส่งให้ไล่สายตาว่าคอลัมน์ตัวชี้วัดลดหลั่นจริง**
- **v5.22.2**: เพิ่มกฎ **รูปคำตอบต้องตรงกับที่ถาม** — ถามค่าก้อนเดียว (สัดส่วนทั้งบริษัท/ยอดรวม) ห้ามคืนตารางจัดอันดับ และกลับกัน (เคสจริง: ถามสัดส่วนสมาชิกทั้งบริษัทของเดือน ส.ค. แต่ได้ Top 10 รายสาขา ซึ่งยังกรองสาขาออกเองอีกด้วย)
- **v5.22.2**: เพิ่มกฎ **บอกขอบเขตสาขาในบรรทัดแรก** ไม่ใช่แค่ footer — เพราะคำถามเดียวกันตอบได้จากสองแหล่งด้วยขอบเขตต่างกัน (เคสจริง: คำถามเดียวกันได้เฉพาะสาขา กทม. จากฝั่ง CRM และได้สาขาต่างจังหวัดจากฝั่ง Sales Out)

**v5.22.1** — ถอดค่าที่ปักไว้ + lint กันไม่ให้กลับมา
- **v5.22.1**: กวาดค่าที่ปักไว้ในกฎออกจาก `member-analysis` · `member-by-branch` · `sales-agent` (2026-10-05): จำนวนสาขา `~88` และข้ออ้าง "~55% vs ~16%" ⇒ เปลี่ยนเป็นข้อความที่ไม่ผูกตัวเลข พร้อมเคสจริงที่ไม่เหลือตัวเลขให้ลอก — **เหตุผลที่ถอดคือกฎ "ห้ามปักค่าที่เปลี่ยนได้" ไม่ใช่เพราะค่าผิด** ⚠️ แก้ความเข้าใจเดิม: ตอนวัดครั้งแรกคอลัมน์ member ของฝั่ง Sales Out เป็น 0 จาก feed ขาดชั่วคราว · ทีม data ซ่อมแล้ว (มิ.ย. 62.1% · ก.ค. 59.3% · ส.ค. 55.4% · ก.ย. 53.6%) ⇒ ค่าเดิมถูกต้องมาตลอด
- **v5.22.1**: เพิ่ม `tools/check-pinned-values.py` + เทสต์ 15 เคส ที่ระดับ repo — กฎข้อนี้มีอยู่แล้วเป็นตัวอักษรและยังสะสมได้ 18 จุด จึงย้ายมาเป็นเครื่องมือตรวจ · ตั้งใจให้ **แคบ** (ไม่ยิงใส่แถว threshold อย่าง `≥80%=🟢`) และ **advisory เป็นค่าเริ่มต้น** เพราะยังยิงเกินใน 2 รูปที่กฎอนุญาต (ตารางหลักฐาน และ ratio ที่บรรยายรูป bug) ซึ่งเขียนเป็นเทสต์ยืนยันไว้ ไม่ใช่กลบ

**v5.22.0** — เปิดใช้ Answer Term Guard เป็น Stop hook (ยืนยันแล้วว่า Cowork รัน hook ได้)
- **v5.22.0**: ปิดคำถามค้างจาก v5.21.0 ว่า "Cowork รัน plugin hook หรือไม่" — **รันได้** หลักฐาน: สเปกปลั๊กอินของ Cowork (`cowork-plugin-management/0.2.2` → `references/component-schemas.md`) ระบุ `hooks/hooks.json` · event `Stop` = "When Claude finishes a response" · command hook คืน `{"decision":"block","reason":"..."}` ⇒ payload ที่เขียนไว้ตั้งแต่ v5.21.0 ถูกต้องอยู่แล้ว · และในเครื่องนี้มีหลักฐาน hook **ยิงจริง** — ปลั๊กอิน CockroachDB ใต้ `rpm\plugin_01J1ZUJcofzWJxiajSBsZ8US` มี `hookEvent: PostToolUse` พร้อม `blockingError` ใน transcript
- **v5.22.0**: ⚠️ **ข้อจำกัดที่พบทีหลังและสำคัญกว่า**: hook โหลดเฉพาะปลั๊กอินที่มาทาง **marketplace/plugin route** — ในเครื่องนี้ `rpm\plugin_*` มี 20+ ปลั๊กอิน (CockroachDB, Figma, Zoom, Box …) แต่ **ไม่มีปลั๊กอิน mcg ตัวใดเลย** และ manifest ของเส้นทาง Skills panel ก็ไม่มี mcg ⇒ ถ้า skill ไปถึง Desktop ทาง Skills panel อย่างเดียว hook จะไม่โหลด ⇒ **ยังไม่ยืนยันว่า hook นี้ยิงจริงใน Cowork ของเรา** ต้องพิสูจน์ด้วยการนับ `hookEvent` ใน transcript (คำสั่งอยู่ใน README หัวข้อ Answer Term Guard) · อีกกับดัก: transcript เคยบันทึก hook ที่ล้มเพราะพาธเพี้ยนเป็น `C:\c\Users\...`
- **v5.22.0**: เพิ่ม `hooks/hooks.json` (event `Stop`, `timeout` 20s) + `hooks-handlers/run-check.sh` ที่เลือก interpreter เองตามลำดับ `ANSWER_GUARD_PYTHON` → `py -3` → `python3` → `python` — เลือก `py` ก่อนเพราะบน Windows `python`/`python3` มักเป็น alias ของ Microsoft Store ที่อาจค้าง (บนเครื่องนี้ทั้งคู่เป็น stub)
- **v5.22.0**: **กัน loop** — handler ปล่อยผ่านทันทีถ้า payload มี `stop_hook_active` ⇒ false positive จะไม่วน block ซ้ำ · และ **fail open ทุกทาง** (transcript อ่านไม่ได้ · ไม่มี interpreter · ตัดสินไม่ทันใน timeout) ⇒ ไม่มีทางที่ hook ที่พังจะค้างคำตอบผู้ใช้
- **v5.22.0**: ใช้ hooks.json **แบบ flat** (event ระดับบนสุด) ตามสเปก Cowork — ต่างจาก `explanatory-output-style` ของ Anthropic ในรีโปนี้ที่ห่อด้วย key `hooks` ⇒ ถ้าฝั่ง Claude Code ไม่ยิง hook ให้สลับไปแบบห่อ
- **v5.22.0**: เทสต์ 18 เคส — เพิ่มเคส `stop_hook_active` ปล่อยผ่านแม้ข้อความสกปรก, transcript ไม่มี path, และยิง launcher จริง 3 ทาง (สกปรก → block · สะอาด → เงียบ · ไม่มี interpreter → exit 0)

**v5.21.0** — Answer Term Guard: ตรวจคำต้องห้ามด้วยเครื่อง ไม่ใช่ให้โมเดลตรวจตัวเอง
- **v5.21.0**: รอบที่ 2 ของเคสเดิม (2026-10-05) คำตอบยังหลุด — รอบนี้หลุด**หนักกว่าเดิม** โดยพิมพ์ `Branch_Code` · `dim_branch` · `Branch_Code_Key` · `Branch_Code_And_Text` · `Store_Name` · `Branch_Text` ใน**กล่อง Insight** และพิมพ์ `ai.poc_fact_sales_with_crm + ai.dim_branch` ใน **footer** ⇒ สรุปว่าการเพิ่มข้อความห้ามอย่างเดียวถึงเพดานแล้ว (สองรอบ สองครั้งที่หลุด) จึงเพิ่ม **ตัวตรวจที่รันได้จริง** แทนการพึ่ง self-check: `answer-guard/check_answer_terms.py` ใช้เกณฑ์จับคำ 6 ข้อเดียวกับ §1 (ขึ้นต้น `ai.` · ลงท้าย `_synapse`/`_count`/`_key`/`_model`/`_color`/`_quantity` · ฟังก์ชัน SQL · snake_case/Pascal_Snake · ชื่อ tool/MCP · ชื่อระบบ) · ยกเว้นบรรทัด 🔒 (ตารางสูตร) · CLI ใช้ได้ทั้งไฟล์และ stdin และคืน exit 1 เมื่อพบ
- **v5.21.0**: เทสต์ 16 เคส (`answer-guard/tests/`) — ฝั่ง fail ใช้**ข้อความจริงที่หลุดถึงผู้ใช้ทั้งสองรอบ** (ไม่ใช่ตัวอย่างสมมติ) ยืนยันจับได้ครบ 11 token · ฝั่ง pass ใช้ข้อความธุรกิจที่มีตัวเลข/หน่วย/฿/ไทย เหมือนคำตอบจริง เพื่อกัน false positive · ครอบคลุม edge case: token ซ้ำนับครั้งเดียว · 🔒 ยกเว้น · transcript อ่านไม่ได้ = **fail open** · ตัดสินเฉพาะ assistant turn สุดท้าย (turn เก่าที่หลุดแล้วไม่ทำให้บล็อกซ้ำ และ turn เก่าที่สะอาดไม่กลบ turn สุดท้ายที่หลุด)
- **v5.21.0**: แนบ Stop-hook handler `hooks-handlers/check_answer_terms_stop.py` **แต่ยังไม่เปิดใช้** — ต้องยืนยันก่อนว่า Cowork/Claude Desktop รัน plugin hook (เคสที่หลุดเกิดบน Desktop) และต้องแก้ชื่อ interpreter ให้ตรงเครื่อง (บน Windows `python` อาจเป็น alias ของ Microsoft Store ที่ค้าง) ⇒ วิธีเปิดและข้อควรระวังอยู่ใน README หัวข้อ "Answer Term Guard"

**v5.20.1** — แก้ 3 ต้นเหตุจากเคสจริง (Claude Desktop, 2026-10-05)
- **v5.20.1**: เคส "Top 10 % Member Sales Contribution" ที่คำตอบออกมาเป็นยอดรวมก้อนเดียว 18.4% และพิมพ์ชื่อคอลัมน์ลงคำตอบ ⇒ แก้ที่ต้นเหตุ 3 จุด (1) **กฎการจัดอันดับ** — `member-by-branch` บังคับว่าคำถามที่มี "Top N / อันดับ / สาขาไหนมากสุด" ต้องได้**ตารางที่มี 1 แถวต่อ 1 รายการ + คอลัมน์อันดับ + ระบุมิติและตัวชี้วัดที่ใช้จัดอันดับ** · 🚫 ห้ามตอบด้วยยอดรวม · ไม่ระบุมิติ/ตัวชี้วัด → ถามกลับด้วย `AskUserQuestion` (2) **กฎนิยาม member** — "สมาชิก" มี 2 ฐาน (ฐานใบเสร็จ vs ฐานยอดขาย) ที่ให้ค่าไม่ตรงกัน ต้องระบุฐานทุกครั้ง ห้ามสลับกลางคำตอบ · ถ้าค่าที่ได้ขัดกับตัวเลขที่ธุรกิจเคยรายงาน **ให้บอกว่าขัด ไม่ใช่ปรับตัวเลขให้ดูเข้าท่า** · และต้องเทียบช่วงเวลา/ขอบเขตสาขา/ฐานให้เป็นเนื้อเดียวกันก่อนสรุป (เคสจริง: 178.17M ของเดือนเดียว vs 184.5M ของทั้งไตรมาส) (3) **🔒 ปิดตารางสูตรเป็นเอกสารภายใน** — เพิ่ม fence ห้ามคัดลอกชื่อคอลัมน์/ฟังก์ชันจากตารางสูตรลงคำตอบ ใน `member-by-branch` · `member-analysis` · `sales-dashboard` (ตามบทเรียน v1.1.11 ที่แก้เฉพาะประโยคกฎ แต่ตารางสูตรยังเป็นแหล่งที่โมเดลลอกคำไปพิมพ์)
- **v5.20.1**: แก้ routing ที่ชนกัน — `sales-dashboard` มีแถว KPI สมาชิกอยู่ในตารางสูตรทั้งที่ description ประกาศว่า SALES ONLY ⇒ agent โหลด `sales-dashboard` มาถาม member · เพิ่มบรรทัดขอบเขตทั้งใน description และเหนือตารางสูตร: คำถามที่มี member เป็นแกน → `member-analysis` / `member-by-branch` และ `member-analysis` เพิ่มทางออกไป `member-by-branch` สำหรับคำถามรายสาขา/จัดอันดับ · เพิ่ม trigger eval ของ `member-by-branch` เป็น 26 เคส (positive 14) ตรวจแล้ว **178 วลีรวมทั้งปลั๊กอิน ไม่มีวลีใดชนกับ positive ของสกิลอื่น**

**v5.20.0** — เพิ่ม skill `member-by-branch` (ตารางรายสาขา member + ใบเสร็จ)
- **v5.20.0**: เพิ่มสกิลที่ 17 `member-by-branch` ปิดช่องว่างที่พบจากเคสจริง (2026-10-05): dashboard "Customer Overview" แสดงตาราง **รายสาขา** ที่มีทั้งยอดขาย ใบเสร็จ และสัดส่วนสมาชิก แต่เดิม**ไม่มีสกิลใดในปลั๊กอินนี้รับคำถามแบบนั้นเลย** (`member-analysis` = ระดับบริษัท/ช่องทาง/generation · `sales-dashboard` = SALES ONLY ไม่มี KPI สมาชิก) ⇒ สกิลใหม่กำหนด grain = สาขา และนิยาม KPI จาก `member_type` / `member_count` / `ticket_count` / `member_group` (ลูกค้าใหม่) · ยกกฎ `AND ticket_count > 0` กัน member tickets ติดลบจากแถว return มาด้วย · เพิ่ม trigger eval 20 เคส และตรวจแล้ว **ไม่มีวลีใดชนกับ positive ของสกิลอื่น** (รวมทั้งปลั๊กอิน 174 วลี) · ระบุข้อจำกัด: คอลัมน์สาขาต้องยืนยันด้วย `pg_describe_table` ก่อน raw query (ห้ามเดาชื่อคอลัมน์) และห้ามนำตัวเลขข้าม platform มาเทียบกัน

**v5.19.21** — เลิก hardcode ช่วงปี FY ในตัวอย่าง SQL
- **v5.19.21**: กวาดทั้งชุดหาค่าที่ "ผูกตาย" ตามบทเรียนจากเคสภูมิภาค: พบตัวอย่าง SQL ที่ hardcode ช่วงปี FY (`'2026-07-01' AND '2026-07-27'`) 8 จุดใน `sales-agent` (6) + `artifact-creator` (2) ซึ่ง **ขัดกับกฎของไฟล์เอง** (ห้าม hardcode ปี) ⇒ เปลี่ยนเป็น placeholder `<fy_curr_start>` / `<max_date>` / `<fy_prev_start>` / `<same_day_prev>` ⇒ ถ้า agent คัดลอกไปใช้ จะดึงจาก anchor เสมอ ไม่ค้างปีเก่า
- **v5.19.20**: เพิ่มกฎ **ห้าม hardcode ค่าภูมิภาค** (ค่ามัน dynamic): ให้ดึงค่าจริงจากระบบก่อนจัดกลุ่ม/รายงาน · ถ้าชื่อที่ผู้ใช้ถามไม่มีในผลลัพธ์ ให้ **เตือนว่าป้ายชื่อถูกจัดกลุ่มใหม่** ไม่ใช่ตอบ 0 · 🚫 ห้ามสรุป "ยอดตก" จากชื่อที่จับคู่ไม่ตรง (ชื่อเปลี่ยน ≠ ยอดหาย) · แนบหลักฐานประกอบแบบระบุวันที่ (2026-09-30): ชุดภูมิภาคเป็นชื่อรวมกลุ่ม กลุ่ม Mobile มี 1–2 สาขา/ภูมิภาค จึงไม่ใช่สาเหตุของยอดตกก้อนใหญ่
- **v5.19.19**: ปิดเคส "ยอดหาย 2.9M" ตามที่ธุรกิจสั่ง: กำหนด **แหล่งมาตรฐานของยอดขาย = "Sales Out" จาก mcg-sales** ในกฎของทุกสกิล (38 ไฟล์) — ถ้าใช้หลายแหล่งต้องเรียกชื่อเป็นภาษาธุรกิจ ("Sales Out (mcg-sales)" · "ยอดขายบริษัท (invoice)") และ **ห้ามพิมพ์ชื่อตาราง/ระบบในคำตอบหรือ footer** (เคสจริง: footer หลุด `ai.daily_sales_snapshot` และคำตอบสลับระหว่างฝั่ง invoice 294.02M กับ Sales Out 296.94M) · `target-achievement` เพิ่มกฎ: ยอดขายจริงสำหรับเทียบเป้าใช้ Sales Out + กฎ VAT (เป้า incl VAT vs Sales Out excl VAT ต้องกำกับฐาน) + ห้ามสลับแหล่งกลางคำตอบ + ทุกตารางใช้ช่วงวันที่เดียวกับ Headline
- **v5.19.18**: ใช้ข้อเสนอ P6: เพิ่ม **trigger eval ให้ครบ 38/38 สกิล** (เดิมมีแค่ 5 ของ inventory) — รวม **655 เคส** (positive 427 · negative 228) · ตรวจแล้ว: JSON ถูกต้องทุกไฟล์ · ไม่มีคำถามซ้ำในไฟล์ · **ไม่มีวลีใดเป็น positive ของมากกว่า 1 สกิล** (ข้อกำหนดสำคัญของการทดสอบ routing) · วลี negatives อ้างสกิลพี่น้อง/ข้ามโดเมนตามจริง · ไม่มีชื่อคอลัมน์/ตาราง/SQL/ตัวเลขสมมติในคำถาม
- **v5.19.17**: ใช้ข้อเสนอ P1: ย่อบล็อกกฎใน **27 สกิลลูก** จาก ~21 บรรทัด (8 KB) → 5 บรรทัด (~1.4 KB) โดย **คงกฎที่ใช้งานจริงครบทุกข้อ** (ห้ามเดา · ห้ามเปิดไส้ใน + เกณฑ์จับคำ + footer · หน่วย/ถามกลับ/ค่าจริง · กระทบยอด + ตัวอย่างห้ามใช้ตอบ) แล้วชี้ไปที่ "§1 ของ skill แม่" ซึ่ง include อยู่แล้ว ⇒ ไฟล์แม่ 6 ไฟล์และไฟล์ที่ไม่มี include (5 ไฟล์ office/software) ยังพกฉบับเต็มไว้
- **v5.19.16**: แก้ตามผลรีวิวความซ้ำ: (1) **ฐานสต็อก** — `business-overview` สอนให้ใช้ Stock_Total_* และห้าม Stock_Quantity ซึ่ง **ตรงข้ามกับกฎธุรกิจ** (คงเหลือ = Stock_Quantity) ⇒ แก้ให้ตรง inventory-agent (2) **footer 3 จุดยังพิมพ์ชื่อตาราง** `ai.daily_sales_snapshot` (ขัดกฎห้ามเปิดไส้ใน) ⇒ เปลี่ยนเป็น "Sales Out (Postgres)" (3) **schema ปลดระวาง** `gold`/`silver` ในตารางแหล่งข้อมูล ⇒ `ai` (4) บล็อกกฎของ `sales-agent` ถูกตัดขาดกลาง (มีบรรทัดลอยแทรก) ⇒ ต่อกลับเป็นบล็อกเดียว (5) `generate-srs` เพิ่ม `AskUserQuestion` ใน allowed-tools (เดิมกฎสั่งให้เรียกแต่ tool ไม่อยู่ใน allowlist) (6) ตัวอย่าง "หน่วยผิด" ในบล็อกทุกไฟล์ใช้เลขจริง 126,395/31,418 ⇒ เปลี่ยนเป็นเลขสมมติ (7) เติมสถานะล่าสุดของตารางรายวันใน business-overview
- **v5.19.15**: ตามผลรีวิว: (1) คำเตือนเทียบ GP ข้ามฐาน (sales-agent) อ้างคอลัมน์เก่า `Moving_Cost_Amount` และตัวเลขที่ล้าสมัย ⇒ เปลี่ยนเป็นเกณฑ์ 2026-09-28 และห้ามอ้างเลขเทียบข้ามฐานจากความจำ (2) `channel-regional` เลิก hardcode ปี (`2026-07-01`/`2025-07-01`) → ใช้ `{{fy_curr_start}}`/`{{fy_prev_start}}` + แก้ alias ที่ติดป้าย FY ผิด off-by-one
- **v5.19.14**: เพิ่ม tool `sales_out_vs_target_base` — ยอด Sales Out (excl VAT) + ค่าแปลง ×1.07 สำหรับเทียบกับเป้า ทั้งแบบทั้งบริษัทและ OFFLINE · skill แม่ระบุกฎ: เป้าเป็นยอดรวม VAT ⇒ ใช้ค่า `*_comparable_incl_vat` และต้องกำกับว่าแปลง 1.07 · ห้าม join ข้าม platform
- **v5.19.13**: เพิ่ม 2 กฎจากเคสจริงรอบล่าสุด: (1) 🚫 **ห้ามวงเล็บชื่อทางเทคนิคต่อท้ายคำธุรกิจ** — รูปแบบที่หลุดซ้ำ ๆ คือ "รุ่น-สี (ชื่อคอลัมน์)" / "Product Master (ชื่อตาราง)" ⇒ ห้ามวงเล็บคำที่ขึ้นต้น `ai.` หรือ snake_case ต่อท้ายคำธุรกิจ (2) 🧮 **กระทบยอดก่อนส่ง** — ผลรวมของแถวในตารางต้องเท่ากับยอดรวมที่เขียน ถ้าไม่ตรงให้หาสาเหตุ/ระบุขอบเขต/แก้ตัวเลข และห้ามสร้างกลุ่ม "อื่น ๆ" ที่ยอดเกินส่วนที่เหลือ (เคสจริง: ตารางรายแบรนด์บวกได้ 27,141 แต่ยอดที่เขียน 26,541)
- **v5.19.12**: ตัดชื่อคอลัมน์ออกจาก **ประโยคกฎ** 29 บรรทัดใน 14 ไฟล์ (เหลือไว้เฉพาะใน SQL/mapping ที่ต้องใช้เขียน query) เพราะโมเดลลอกคำจากประโยคกฎไปพิมพ์ในคำตอบ · และ `product-agent` สั่งห้ามถามกลับสำหรับ "มีกี่รุ่น"/"จำนวนรุ่น"/"กี่รุ่น" โดยตรง — ให้ตอบจำนวนรุ่น-สีทันที ถ้าจะถามให้ถามเรื่องขอบเขต (ทั้งระบบ vs กรองแบรนด์/หมวด) แทน
- **v5.19.11**: แก้ root cause ของการเปิดไส้ใน: **template footer ในไฟล์เองมีคำต้องห้าม** — ลบ "(Synapse)" ออกจาก footer ทุกจุด (12 จุดใน 5 ปลั๊กอิน) เพราะโมเดลลอกตาม template ของไฟล์ · และย้ายกฎ 🙈 ห้ามพิมพ์ชื่อตาราง/คอลัมน์/tool/SQL ขึ้นเป็น **ข้อแรกสุดของบล็อกกฎ** ในทุก skill (จากเดิมอยู่ข้อ 6) ให้ความสำคัญสูงสุด
- **v5.19.10**: เพิ่มการตีความตามที่ผู้ใช้เลือก: **ถามกลับเฉพาะเมื่อกำกวมจริง** — "มีกี่รุ่น"/"จำนวนรุ่น" (ระบุหน่วยแล้ว) ตอบเป็นรุ่น-สีได้เลย · ที่ต้องถามคือ "จำนวน/กี่/เท่าไหร่" ที่ไม่ระบุหน่วย หรือคำถามที่ขาดช่วงเวลา/มิติที่จำเป็น — ระบุตัวอย่างทั้งสองฝั่งไว้ในบล็อกกฎทุก skill
- **v5.19.9**: ประกาศ **`AskUserQuestion`** ใน frontmatter `tools:` ของทุก skill ที่มีรายการ tools อยู่แล้ว (34 ไฟล์) ตามที่ผู้ใช้เลือก — เพื่อให้เรียก tool ได้แน่นอนเมื่อต้องถามกลับ · ไฟล์ที่ไม่มี `tools:` (artifact-creator, email-digest, email-template, generate-srs) ไม่เติม key ใหม่ เพราะการสร้าง allowlist ขึ้นมาอาจตัด tool MCP อื่นของสกิลนั้น · แก้ frontmatter ที่พังจริง 2 ไฟล์: `sales-agent` (บรรทัด note หลุดเข้าไปใน description block จน YAML พัง — ย้ายไปไว้ในเนื้อไฟล์) และ `ms-excel` (description เป็นบรรทัดเดียวมี ": " ทำให้ YAML ไม่ผ่าน — เปลี่ยนเป็น folded block) ⇒ ตอนนี้ frontmatter ทั้ง 38 ไฟล์ parse ผ่านหมด
- **v5.19.8**: เปลี่ยนกฎ "ห้ามเปิดเผยภายใน" จากรายชื่อคำ (ซึ่งโมเดลลอกคำจากไฟล์มาพิมพ์เอง) เป็น **เกณฑ์จับคำ** — ห้ามคำที่ขึ้นต้น `ai.` · ลงท้าย `_synapse`/`_count`/`_key`/`_model`/`_color`/`_quantity` · ชื่อฟังก์ชัน SQL · snake_case · ชื่อ tool พร้อมเตือนให้ตรวจซ้ำก่อนส่ง (รวม Insight + footer) · เพิ่ม check นี้เข้า Final Validation ของทุกไฟล์แม่ (product/inventory/sales/crm/target + business-overview §7)
- **v5.19.7**: เพิ่มกฎ 🔢 **หน่วยต้องตรงประเภท** (SKU ≠ ชิ้น · รุ่น-สี ≠ ชิ้น — ห้ามเขียน "SKU 126,395 ชิ้น") และ **ตัวเลขที่นับได้ต้องเป็นค่าจริง (COUNT(DISTINCT)) ไม่ใช่ค่าประมาณ (APPROX_)** เพราะพบเคสจริงที่ตอบ 32,147 (ค่าประมาณ) ขณะที่ค่าจริงคือ 31,418 = คลาด 2.3% และคำตอบเดียวกันให้เลขไม่ตรงกันคนละรอบ · `product-agent` เพิ่มกฎสัดส่วน: ต้องใช้เศษและส่วนขอบเขตเดียวกัน (เคสจริง "MC = 53.8% ของทั้งหมด" มาจาก 17,291÷32,147 คนละขอบเขต ที่ถูกคือ 65% ในบรรดาที่ระบุแบรนด์)
- **v5.19.6**: เพิ่ม **รายการคำต้องห้าม** ในบล็อกกฎทุก skill — ห้ามปรากฏในคำตอบที่ผู้ใช้เห็นเด็ดขาด: `ai.dim_article` · `ai.fact_*` · `Article_Key` · `Article_Model` · `Article_Model_Color` · `item_code` · `model_color` · `sku_count` · `model_color_count` · ชื่อ tool/MCP · SQL พร้อมคำธุรกิจที่ให้ใช้แทน (จำนวน SKU / จำนวนรุ่น (รุ่น-สี) / จำนวนชิ้น · "ข้อมูลสินค้าในระบบ" · footer = แหล่งกว้าง + as-of) — เพราะ agent ยังพิมพ์ชื่อคอลัมน์ในตารางคำตอบแม้มีกฎห้ามแล้ว
- **v5.19.5**: เพิ่มบรรทัดบังคับในบล็อกกฎทุก skill: 🚫 ห้ามพิมพ์ชื่อตาราง/คอลัมน์/tool/SQL ในคำตอบที่ผู้ใช้เห็น **รวมทั้งกล่อง Insight และ Data Footer** · แก้ความขัดแย้ง "มีกี่รุ่น": คำว่า "รุ่น" = หน่วยที่ระบุแล้ว ⇒ ตอบเป็นรุ่น-สีได้เลย ไม่ต้องถามกลับ (ฝั่ง sales/pricing แก้ให้ตรงกับ product/inventory) · `stock-health` เพิ่มวลีนำทางจำนวน ("สต็อกมีกี่รุ่น-สี") · `assortment-summary` เตือนว่า "รวม" ของตาราง ≠ ยอดทั้ง master
- **v5.19.4**: เวลาถามกลับ/ยืนยันกับผู้ใช้ ให้เรียก tool **`AskUserQuestion`** เสมอ (ตัวเลือก 2–4 ข้อที่เลือกได้จริง · header สั้น + คำถามชัด) — 🚫 ห้ามพิมพ์คำถามลอย ๆ ในคำตอบ · ทั้ง 38 skill มีข้อกำหนดนี้ในบล็อกกฎ และไฟล์แม่ของแต่ละปลั๊กอินมีสเปกวิธีเรียก · ตัวอย่าง "ถาม: ..." ในไฟล์ = เนื้อหาที่ใส่ใน tool call
- **v5.19.3**: แก้ตามผลตรวจ: ถามกลับแบบ 3 ตัวเลือก (SKU / รุ่น (รุ่น-สี) / ชิ้น) แทนการแยก «รุ่น» ออกมา · ติดหน่วย Tickets (ใบเสร็จ) และตาราง Member (฿/ใบ/ชิ้น) · `total_quantity` = จำนวนชิ้น · `pricing-promotion` ให้ถามกลับก่อนค่อยรัน SQL · `category-hierarchy` นับ SKU/รุ่น-สี เฉพาะช่วง FY ปัจจุบัน (FILTER) ให้ตรงหัวตาราง · ระบุกฎตอบ "รับของเข้า" เป็นจำนวนชิ้นในไฟล์แม่
- **v5.19.2**: ย้ำกฎ **ห้ามเดาข้อมูลมาตอบ** (ใช้กับทุก runtime โดยเฉพาะ Claude Desktop / Cowork) ใน **ทุก skill** ของปลั๊กอิน — ทุกตัวเลข/ข้อเท็จจริงต้องมาจากผลการเรียก tool จริงในบทสนทนาและอ้างอิงกลับได้ · เรียกแล้วไม่พบข้อมูลให้ตอบว่า "ไม่พบข้อมูล" ตามจริง (แยกจาก 0) · ห้ามเดา/ประมาณ/แต่งตัวเลข/ตอบจากความจำของโมเดล
- **v5.19.1**: กฎการนับจำนวน — "จำนวนรุ่น" = **รุ่น-สี** (ไม่ใช่รุ่น ไม่ใช่ SKU) · "จำนวน/กี่" ที่ไม่ระบุหน่วยต้อง **ถามกลับ** (SKU / รุ่น-สี / ชิ้น) · ทุกคำตอบที่เป็นจำนวนต้องระบุหน่วย — วางกฎที่ `sales-agent` (ไฟล์แม่) และปรับหน่วย/ตารางในสกิลลูก

## Answer Term Guard

ตัวตรวจคำต้องห้ามในคำตอบ — แทนการให้โมเดลตรวจตัวเอง (ซึ่งหลุดซ้ำ 2 ครั้งในวันที่ 2026-10-05)

```bash
python answer-guard/check_answer_terms.py draft.md   # หรือ cat draft.md | python answer-guard/check_answer_terms.py
python -m unittest discover -s answer-guard/tests -v # 16 เคส
```

- ตรวจตาม**เกณฑ์จับคำ 6 ข้อ**เดียวกับบล็อกกฎ §1: ขึ้นต้น `ai.` · ลงท้าย `_synapse`/`_count`/`_key`/`_model`/`_color`/`_quantity` · ชื่อฟังก์ชัน SQL · snake_case/Pascal_Snake · ชื่อ tool/MCP · ชื่อระบบ
- เคสทดสอบเป็น**ข้อความจริงที่หลุดถึงผู้ใช้** (ชื่อคอลัมน์ในกล่อง Insight, ชื่อตารางใน footer) + ข้อความธุรกิจที่ต้องผ่าน (ไทย · ฿ · หน่วย) ⇒ กันทั้งการพลาดและการจับผิด
- บรรทัดที่ขึ้นต้นด้วย 🔒 (ตารางสูตร) ได้รับยกเว้น

**ติดตั้งเป็น Stop hook แล้ว — แต่ยังไม่ยืนยันว่ายิงจริงใน Cowork ของเรา** — `hooks/hooks.json` เรียก `hooks-handlers/run-check.sh` ซึ่งเลือก interpreter เอง (`ANSWER_GUARD_PYTHON` → `py -3` → `python3` → `python`) แล้วส่งต่อให้ `hooks-handlers/check_answer_terms_stop.py`

- ✅ สเปกปลั๊กอินของ Cowork ระบุ `hooks/hooks.json` · event `Stop` = "When Claude finishes a response" · command hook คืน `{"decision":"block","reason":"..."}` ตรงกับ payload ที่ handler ส่งอยู่แล้ว
- 🚫 **hook โหลดเฉพาะปลั๊กอินที่มาทาง marketplace/plugin route** — ตรวจในเครื่องนี้ (2026-10-05): ปลั๊กอินที่ materialize ใต้ `rpm\plugin_*` (CockroachDB, Figma, Zoom …) มี hook ครบและเคยยิงจริง (`PostToolUse` ×7 · `UserPromptSubmit` ×2) แต่ **ไม่มีปลั๊กอิน mcg ตัวใดอยู่ใต้ `rpm\`** และ manifest ของเส้นทาง Skills panel (`skills-plugin\...\manifest.json`) ก็ไม่มี mcg ⇒ ถ้า skill ไปถึง Desktop ทาง Skills panel อย่างเดียว `hooks\hooks.json` จะ **ไม่ถูกโหลด**
- 🔍 **วิธีพิสูจน์ (ground truth เร็วกว่าเอกสาร)** — เปิด session ที่ปลั๊กอินติดตั้งแล้ว ถามคำถามที่ล่อให้พิมพ์ชื่อคอลัมน์ แล้วนับ event ใน transcript: `grep -rho '"hookEvent":"[A-Za-z]*"' "$APPDATA/Claude/local-agent-mode-sessions" --include=*.jsonl | sort | uniq -c` · ไม่เห็น `Stop` = hook ไม่ยิง
- ⚠️ **กับดัก path บน Windows** — transcript ในเครื่องนี้เคยบันทึก hook ที่ล้มเหลวเพราะพาธเพี้ยนเป็น `C:\c\Users\...` (`${CLAUDE_PLUGIN_ROOT}` ถูกแทนที่ถูก แต่พาธต่อท้ายเพี้ยน) ถ้าเจออาการนี้ ให้เลิกเรียกผ่าน `bash` แล้วเรียก interpreter ตรง ๆ ใน `command`
- ⚠️ **Cowork ใช้ hooks.json แบบ flat** (event อยู่ระดับบนสุด) ต่างจากปลั๊กอินของ Anthropic ในรีโปนี้ (`explanatory-output-style`) ที่ห่อด้วย key `hooks` — ที่นี่ใช้แบบ flat ตามสเปก Cowork ถ้าฝั่ง Claude Code ไม่ยิง hook ให้สลับไปแบบห่อ
- ✅ **กัน loop** — ถ้า payload มี `stop_hook_active` จะปล่อยผ่านทันที ⇒ false positive ไม่วน block ซ้ำ
- ✅ **fail open ทุกทาง** — อ่าน transcript ไม่ได้ · ไม่มี interpreter · hook ไม่ทันใน 20 วินาที ⇒ ปล่อยคำตอบผ่าน ไม่ค้างงานผู้ใช้
- ⚠️ เลือก `py -3` ก่อน `python` เพราะบน Windows `python`/`python3` มักเป็น alias ของ Microsoft Store (บนเครื่องนี้ทั้งคู่เป็น stub ที่อาจค้าง) · ตั้ง `ANSWER_GUARD_PYTHON` เพื่อล็อก interpreter เช่นตัวที่แถมมาใต้ `C:\ProgramData\McGroup\Claude\mcp\python3-standalone`
- ⚠️ handler อ่าน transcript รูปแบบ `{"type":"assistant","message":{...}}` ต่อบรรทัด — ถ้าเปลี่ยนรูปแบบจะ fail open (ไม่บล็อก) ไม่ใช่บล็อกผิด
- 🚫 ปิดได้โดยลบ `hooks/hooks.json`

### Changelog
- **v3.0.0**: Migrated to PostgreSQL + pgvector. New tools: `sales_agent`, `pg_describe_table`, `pg_list_tables`. SQL syntax updated to PostgreSQL. Added `FY_Year` column support. SQM threshold ≥50.
- **v2.2.5**: MSSQL version (deprecated)

## Skills

| Skill | Role | หน้าที่ |
|-------|------|---------|
| `sales-agent` | MC Group Sales Agent | กฎ สูตร KPI และ SQL rules หลัก (shared foundation) |
| `sales-dashboard` | Data Analyst | สรุปภาพรวม Sales Performance FY28 vs FY27 แยก Channel |
| `sales-sqm` | Retail Operations Expert | วิเคราะห์ Sales per Sqm. แยกสาขา/จังหวัด Top 5 / Bottom 5 |
| `discount-margin` | Financial & Planning Analyst | วิเคราะห์ Discount% vs Margin% แยก Category/Product |
| `member-analysis` | CRM & Sales Strategy Analyst | สัดส่วน Member vs Non-Member, ATV, UPT |
| `channel-regional` | Supply Chain & Retail Planner | สัดส่วนยอดขายแยก Regional x Channel + Stock Allocation |
| `abc-analysis` | Inventory & Merchandising Analyst | ABC Analysis + Hero/Slow-moving Articles |
| `collection-sales` | Collection Performance Analyst | ยอดขายของ collection ที่ระบุชื่อ (คอลแลป/แคปซูล) รายเดือน/ช่องทาง/สาขา/รุ่น-สี |

## Architecture

```
skills/
├── sales-agent/
│   ├── SKILL.md                     ← rules, SQL, KPIs, thresholds (Sales Out = fact table)
│   └── references/                  ← data-context, columns/, query-templates, tool-table-map, tool-name-map
├── sales-dashboard/     ← #[[file:../sales-agent/SKILL.md]] + role prompt
├── sales-sqm/           ← #[[file:../sales-agent/SKILL.md]] + role prompt
├── discount-margin/     ← #[[file:../sales-agent/SKILL.md]] + role prompt
├── member-analysis/     ← #[[file:../sales-agent/SKILL.md]] + role prompt
├── channel-regional/    ← #[[file:../sales-agent/SKILL.md]] + role prompt
├── collection-sales/    ← #[[file:../sales-agent/SKILL.md]] + role prompt (ข้ามแหล่ง: ข้อมูลสินค้า + Sales Out)
└── abc-analysis/        ← #[[file:../sales-agent/SKILL.md]] + role prompt

tool-name-guard/         ← old tool-name fixture (baseline e275c01) + scanner + tests
answer-guard/            ← answer-term guard + Stop hook
```

แต่ละ skill ย่อย include กฎหลักผ่าน `#[[file:...]]` — ไม่ซ้ำซ้อน แก้ที่เดียวมีผลทุก role.

## MCP Tools (Synapse — toolset `retail_sales_synapse_tools`)

| Tool | Description |
|------|-------------|
| `sales_agent_synapse` | Execute read-only T-SQL SELECT บน 4 object: `ai.daily_sales_snapshot` (**Sales Out — แหล่งเดียวที่ตอบได้**), `ai.dim_article`, `ai.dim_branch`, `ai.fact_sales_and_stock_daily` (allowlisted แต่ **ไม่ใช่ Sales Out** — ห้ามใช้ตอบ) · สูงสุด 1,000 แถว |
| `retail_sales_schema_cheatsheet_synapse` | รายชื่อคอลัมน์ + ชนิดข้อมูลของทั้ง 4 object (เรียกครั้งเดียวต่อ conversation) |
| `search_columns_synapse` | ค้นชื่อคอลัมน์ (`schema='ai'`, `pattern='%...%'`) |
| `dim_branch_list_synapse` · `dim_branch_summary_synapse` · `dim_product_list_synapse` · `dim_product_summary_synapse` · `dim_channel_list_synapse` · `dim_vendor_list_synapse` · `dim_salesman_list_synapse` | master/dimension |

### Fixed measure tools — fact-based, **ไม่อยู่ใน `tools:` list ของ skill ใดเลย**

`max_sold_date_synapse` · `dashboard_kpi_overall_synapse` · `dashboard_by_channel_synapse` ·
`discount_margin_by_category_synapse` · `subchannel_breakdown_synapse` · `top_models_synapse` ·
`sales_by_gender_synapse` · `regional_sales_yoy_synapse` · `ecom_platform_breakdown_synapse` ·
`top_products_synapse` · `top_salesmen_synapse` · `sales_per_sqm_top_synapse` ·
`pricing_sales_type_synapse` · `vendor_ranking_synapse` · `geo_district_top_synapse` ·
`color_trend_synapse` · `store_cluster_comparison_synapse` · `mcl_hierarchy_synapse`

ทุกตัวอ่าน `ai.fact_sales_and_stock_daily` (คนละ population) ⇒ **ไม่มี skill ไหนประกาศใน `tools:`
จึงเรียกไม่ได้** · คำถามที่ tool เหล่านี้เคยตอบ ให้เขียน raw SQL บน snapshot ตาม
`skills/sales-agent/references/query-templates.md` (แต่ละ template มีบรรทัด "Fixed tool: **none**")
· guard: `tool-name-guard/check_tool_names.py` (rule `fact-tool-in-tools-list`)

- 🚫 **`describe_table_synapse` อย่าใช้** — statement ของมันพังเองและคืนค่าว่าง (A08 report 12, F-01)
- 🚫 ไม่มี tool เทียบเป้าในชุดนี้ → `mcg-target-agent`

## Database

- **Engine**: Microsoft Azure Synapse (schema `ai`)
- **Sales Out table**: `ai.daily_sales_snapshot` — **132 คอลัมน์** · เฉพาะแถวขาย (no stock-only rows, no selling-row filter) · `MAX(sold_date)` = **2026-12-01** (วัด 2026-12-03) · Restricted (AIW-APR-015): aggregate output only
- **Not Sales Out**: `ai.fact_sales_and_stock_daily` — 56 คอลัมน์, แยก population (มีทั้งแถวขายและแถวสต็อก), `MAX(Date_Key)` = 2026-12-02 · เป็นแหล่งที่ **fixed tool ทุกตัวอ่าน** ⇒ ห้ามใช้ตัวเลขเป็น Sales Out
- **Dimensions**: `ai.dim_article` (66) joined on `item_code` = `Article_Key` · `ai.dim_branch` (143) joined on `branch_code` = `Branch_Code_Key`
- **Connection**: MCP server alias **`mcg-sales-out-agent`** — plugin-local alias; same endpoint/key as `synapse-sales` (used by `mcg-executive-agent`). Host config must map it, otherwise every tool resolves to nothing

### ข้อจำกัดของข้อมูล (ต้องกำกับเมื่อรายงาน)
- **`cogs` และ `standard_cost_adj` เป็น NULL 100% ตั้งแต่ 2026-11-01** (มีค่าถึง 2026-10-31) ⇒ margin/กำไรของ พ.ย. 2026 เป็น `[MISSING: cogs not populated 2026-11-01+]` · ห้ามตอบ 0 · ห้ามแทนด้วย fact · ห้ามใช้ `Gross` (snapshot ไม่มีคอลัมน์นี้)
- **กำไรคำนวณเอง** — `gross = total_exc_vat_price − cogs` · `margin = gross / total_exc_vat_price` · `cogs` กับ `standard_cost_adj` เป็นคนละฐาน (36.58% vs 24.97%) ⇒ ห้ามสลับ
- **Row multiplicity** — 439,919 แถวบน 421,548 คีย์ (พ.ย. 2026) ⇒ ห้าม dedupe และห้าม join 1:1 · ผลรวมมาจาก `SUM` บนทุกแถว
- **Revenue/quantity ตรงกับ Postgres** 0.0002% / 1 ชิ้น · **ใบเสร็จ (`utp_count`) ต่างจาก Postgres +6 ใบ (327,044 vs 327,038 พ.ย. 2026; 1,779/93,611 แถวต่างในช่วง 2026-11-01..07)** · จำนวนแถวต่างเพราะ multiplicity ไม่ใช่ข้อมูลหาย
- **ไม่ใช่ตัวเลขของ fact table** — คนละ object คนละ population · วันล่าสุด **provisional** · คอลัมน์เงินเป็น `float` ⇒ ไม่มีการกระทบยอดถึงระดับสตางค์
- **Ticket พร้อมใช้** — `utp_count` populated (ticket measure ตาม TM 2026-12-23; 327,044 ใบ พ.ย. 2026) ⇒ ATV/UPT ทำได้ด้วย raw SQL

## References

`skills/sales-agent/references/` — loaded on demand, not inlined into the skill:

| File | Contents |
|---|---|
| `data-context.md` | All 10 allowlisted tables: domain, owner agent, grain, freshness, key columns, allowed use, boundary, the do-not-combine rule, cross-source caveats |
| `columns/<table>.md` | One file per table: ordinal, column, type, length, nullable — **10 files, 728 rows**, generated from report 87 (catalogue read 2026-12-03) |
| `query-templates.md` | 21 query templates by question type on the snapshot (freshness, KPI, margin with the coverage guard, channel, regional, product, model/colour/size, salesman, sqm, discount, member aggregate, counts), plus the fact→snapshot column map |
| `tool-table-map.md` | Each `retail_sales_synapse_tools` tool → table(s) → metric/purpose → caveat, with the fact-based tools marked not-Sales-Out |
| `tool-name-map.md` | Pre-migration tool → current tool, derived from baseline `e275c01` |

## Dashboard / skill naming

The dashboard and every skill must call the **`*_synapse`** tool names through the plugin-local
server prefix **`mcp__plugin_mcg-sales-out-agent_mcg-sales-out-agent__`**; the old Postgres names
(`max_sold_date`, `sales_agent`, `pg_describe_table`, …) no longer resolve. Sales Out numbers come
from **raw `sales_agent_synapse` on `ai.daily_sales_snapshot`** — the fixed measure tools are
fact-based and are not in any Sales Out `tools:` list. Guard: `python tool-name-guard/check_tool_names.py`
(`python -m unittest discover -s tool-name-guard/tests`).

> ⚠️ **The dashboard is a separate host, not this plugin.** A dashboard screenshot still showing
> `max_sold_date`, `dashboard_kpi_overall` or `dashboard_by_channel` is reading a **deployed copy of
> the old `sales-agent` server / skill cache** (a pinned plugin or a cached skill bundle). This PR
> fixes the plugin source at this commit; it does not reach that host. That host must be redeployed
> to this commit (or later) and its cache cleared. Until then its figures and labels are fact-table
> output, not Sales Out — do not carry them into a Sales Out answer. Symptoms to check: a
> `max_sold_date` or `dashboard_*` tool still listed as callable, a 4 Dec freshness, a
> "no `ticket_count`" note, and a region/branch label that matches the fact table.

## Usage

พิมพ์คำถามตรงๆ:
- "สรุปภาพรวมยอดขาย" → triggers `sales-dashboard`
- "Sales per sqm สาขาไหนดีสุด" → triggers `sales-sqm`
- "Category ไหน discount สูงเกินไป" → triggers `discount-margin`
- "สัดส่วน Member เป็นเท่าไหร่" → triggers `member-analysis`
- "ยอดขายแยกตามภาค" → triggers `channel-regional`
- "สินค้าขายดี/สต็อกจม" → triggers `abc-analysis`
