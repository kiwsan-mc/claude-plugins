# MCG CRM Agent

MC Group CRM & Member Analyst Agent plugin for Claude Code / Cowork.

วิเคราะห์ลูกค้า/สมาชิก (member) รายตัว, การแบ่ง segment, ส่วนลดสมาชิก, การคืนสินค้า และ ticket/ATV ด้วยภาษาธรรมชาติ (Thai/English) ผ่าน Synapse MCP tools บนตาราง `ai.fact_sales_with_crm`

## Version

- **v1.2.2**: ตามคำตัดสิน TM 2026-12-24 — แยกนิยาม `Count_Sku_Ticket` / `Count_Promotion_Ticket` เป็น **จำนวนบิล** (ไม่ใช่ 0/1 flag): `Count_Sku_Ticket` = `+1` ต่อ SKU ของสินค้าในบิลขาย · `-1` ต่อรายการคืน → `SUM` = จำนวนบิลของสินค้านั้น / SKU-bills ("สินค้านั้นมีกี่บิล", "SKU ขายไปทั้งหมดกี่บิล") · `Count_Promotion_Ticket` = `+1` ต่อรายการโปรในบิลขาย · `-1` ต่อรายการคืน → `SUM` = จำนวนบิลที่ใช้โปร ("โปรนั้นซื้อไปกี่บิล") · `Group_Bill_CRM` ยังเป็น 0/1 flag · `member-discount` เพิ่มบรรทัด: จำนวนบิลที่ใช้โปร = `SUM(Count_Promotion_Ticket)` → `promotion_tickets`; 🚫 ไม่ใช่ `COUNT(DISTINCT Code)`
- **v1.2.1**: เปลี่ยนชื่อตาราง CRM fact เป็น `ai.fact_sales_with_crm`
- **v1.2.0**: อัปเดตตาม schema จริงของ `ai.fact_sales_with_crm` — `Customer_Code`, `Code`, `Price_After_Discount_Exclude_VAT`; เพิ่ม 3 tools `[ai]`-only (`member_lifecycle_synapse`, `member_basket_synapse`, `member_promotion_synapse`); แก้ scope เป็น 596 สาขา / 76 จังหวัด; ลบ pinned values ที่ล้าสมัย (2025-07-01, 86.7%, 3.5M)
- **v1.1.19**: เก็บตกค่าที่ปักไว้ที่ lint ยังจับได้หลัง sweep แรก — `39.59%` (Discount% ตัวอย่างในช่วงเดียวกัน) · `~36%` (coverage ของ gender จาก bigdata ทั้งใน §5 และ `member-segmentation`) · `null 90%` (Province_Analysis/Head_Count_Ticket/Reference_Code) · `~1.5%` (สัดส่วนรายการที่มีส่วนลดสมาชิก) ⇒ เปลี่ยนเป็นข้อความที่ไม่ผูกตัวเลข + "อ่านค่าจริงจาก tool แล้วระบุทุกครั้ง"

**v1.1.19** — บอกขอบเขตสาขาในบรรทัดแรก ไม่ใช่ซ่อนที่ footer
- **v1.1.19**: ผลทดสอบจริงใน Claude Desktop (2026-10-05): คำถามเดียว ("Top 10 สาขาที่มีสัดส่วนสมาชิกสูงสุด") ถูกตอบจากที่นี่ด้วยสาขา กทม. ทั้งหมด ขณะที่อีกครั้งหนึ่งถูกตอบจากฝั่ง Sales Out ด้วยสาขาต่างจังหวัด โดยผู้ใช้แยกได้จาก footer บรรทัดเดียว ⇒ เพิ่มกฎใน §0 ข้อ 1: **ต้องบอกขอบเขตสาขาในบรรทัดแรกของคำตอบ** (กฎเดิมบอกแค่ให้ระบุว่าเป็น subset ซึ่งยังหลุดไปอยู่แต่ footer)

**v1.1.18** — ถอดค่าที่ปักไว้ (live values) ออกจากกฎ + เติม guard ให้บล็อกหลักฐาน
- **v1.1.18**: กวาดค่าที่ปักไว้ในกฎออกทั้งปลั๊กอิน (2026-10-05): `~86.7%` `≈16.6%` `~64%` `~62%` `~4-9%` และจำนวนสาขา `~88` ทุกจุด ⇒ เปลี่ยนเป็นข้อความที่ไม่ผูกตัวเลข ("แถวส่วนใหญ่ `Member_Code` ว่าง" · "ครอบคลุมเฉพาะบางสาขา กทม.+ออนไลน์") ให้อ่านค่าจริงจาก tool ทุกครั้ง ตามหลักการที่บันทึกไว้แล้วว่า **กฎต้องไม่ปักค่าที่เปลี่ยนได้**
- **v1.1.18**: ข้ออ้าง "Postgres ~55% ของยอดขาย vs CRM ~16%" ใน §0 ถูกถอดออกทั้งตัวเลข — **เหตุผลคือกฎ "ห้ามปักค่าที่เปลี่ยนได้" ไม่ใช่เพราะค่าผิด** ⚠️ แก้ความเข้าใจเดิม (2026-10-05): ตอนวัดครั้งแรกคอลัมน์ member ของฝั่ง Sales Out เป็น 0 จาก **feed ขาดชั่วคราว** จึงเข้าใจผิดว่าค่า ~55% ล้าสมัย · ทีม data ซ่อมแล้ววันเดียวกัน ค่ากลับมาปกติ — มิ.ย. 62.1% · ก.ค. 59.3% · ส.ค. 55.4% · ก.ย. 53.6% ⇒ **ค่า ~55% เดิมถูกต้องมาตลอด** เหลือไว้แต่หลักการว่า scope + นิยามต่างกัน ห้ามอ้างสัดส่วนของแหล่งหนึ่งเป็นของอีกแหล่ง พร้อมเคสจริงที่ไม่เหลือตัวเลขให้ลอก
- **v1.1.18**: บล็อกหลักฐานส่วนลด (เดิมมีวันที่แต่ไม่มี guard) เติม 🚫 **ห้ามนำตัวเลขในบล็อกนี้ไปตอบ** ให้ชัด ตามรูปแบบที่กำหนด

**v1.1.17** — แหล่งมาตรฐานของยอดขาย = Sales Out (mcg-sales)
- **v1.1.17**: ปิดเคส "ยอดหาย 2.9M" ตามที่ธุรกิจสั่ง: กำหนด **แหล่งมาตรฐานของยอดขาย = "Sales Out" จาก mcg-sales** ในกฎของทุกสกิล (38 ไฟล์) — ถ้าใช้หลายแหล่งต้องเรียกชื่อเป็นภาษาธุรกิจ ("Sales Out (mcg-sales)" · "ยอดขายบริษัท (invoice)") และ **ห้ามพิมพ์ชื่อตาราง/ระบบในคำตอบหรือ footer** (เคสจริง: footer หลุด `mcg_aiplatform_sales` และคำตอบสลับระหว่างฝั่ง invoice 294.02M กับ Sales Out 296.94M) · `target-achievement` เพิ่มกฎ: ยอดขายจริงสำหรับเทียบเป้าใช้ Sales Out + กฎ VAT (เป้า incl VAT vs Sales Out excl VAT ต้องกำกับฐาน) + ห้ามสลับแหล่งกลางคำตอบ + ทุกตารางใช้ช่วงวันที่เดียวกับ Headline
- **v1.1.16**: ใช้ข้อเสนอ P6: เพิ่ม **trigger eval ให้ครบ 38/38 สกิล** (เดิมมีแค่ 5 ของ inventory) — รวม **655 เคส** (positive 427 · negative 228) · ตรวจแล้ว: JSON ถูกต้องทุกไฟล์ · ไม่มีคำถามซ้ำในไฟล์ · **ไม่มีวลีใดเป็น positive ของมากกว่า 1 สกิล** (ข้อกำหนดสำคัญของการทดสอบ routing) · วลี negatives อ้างสกิลพี่น้อง/ข้ามโดเมนตามจริง · ไม่มีชื่อคอลัมน์/ตาราง/SQL/ตัวเลขสมมติในคำถาม
- **v1.1.15**: ใช้ข้อเสนอ P1: ย่อบล็อกกฎใน **27 สกิลลูก** จาก ~21 บรรทัด (8 KB) → 5 บรรทัด (~1.4 KB) โดย **คงกฎที่ใช้งานจริงครบทุกข้อ** (ห้ามเดา · ห้ามเปิดไส้ใน + เกณฑ์จับคำ + footer · หน่วย/ถามกลับ/ค่าจริง · กระทบยอด + ตัวอย่างห้ามใช้ตอบ) แล้วชี้ไปที่ "§1 ของ skill แม่" ซึ่ง include อยู่แล้ว ⇒ ไฟล์แม่ 6 ไฟล์และไฟล์ที่ไม่มี include (5 ไฟล์ office/software) ยังพกฉบับเต็มไว้
- **v1.1.14**: แก้ตามผลรีวิวความซ้ำ: (1) **ฐานสต็อก** — `business-overview` สอนให้ใช้ Stock_Total_* และห้าม Stock_Quantity ซึ่ง **ตรงข้ามกับกฎธุรกิจ** (คงเหลือ = Stock_Quantity) ⇒ แก้ให้ตรง inventory-agent (2) **footer 3 จุดยังพิมพ์ชื่อตาราง** `mcg_aiplatform_sales` (ขัดกฎห้ามเปิดไส้ใน) ⇒ เปลี่ยนเป็น "Sales Out (Postgres)" (3) **schema ปลดระวาง** `gold`/`silver` ในตารางแหล่งข้อมูล ⇒ `ai` (4) บล็อกกฎของ `sales-agent` ถูกตัดขาดกลาง (มีบรรทัดลอยแทรก) ⇒ ต่อกลับเป็นบล็อกเดียว (5) `generate-srs` เพิ่ม `AskUserQuestion` ใน allowed-tools (เดิมกฎสั่งให้เรียกแต่ tool ไม่อยู่ใน allowlist) (6) ตัวอย่าง "หน่วยผิด" ในบล็อกทุกไฟล์ใช้เลขจริง 126,395/31,418 ⇒ เปลี่ยนเป็นเลขสมมติ (7) เติมสถานะล่าสุดของตารางรายวันใน business-overview
- **v1.1.13**: กำหนดคอลัมน์ส่วนลดในตาราง `fact_sales_with_crm` — **"ส่วนลด" (ยอดรวม) = `Discount_Exclude_VAT`** และ `Discount_CRM_Exclude_VAT` = ส่วนลดเฉพาะสมาชิก (CRM) เท่านั้น · ขนาดต่างกัน ~513 เท่า (30 วัน: รวม ฿72,782,318.86 · CRM ฿141,838.72) · tool ฝั่ง CRM 5 ตัวคืนทั้ง `discount` และ `crm_discount` แล้ว
- **v1.1.12**: เพิ่ม 2 กฎจากเคสจริงรอบล่าสุด: (1) 🚫 **ห้ามวงเล็บชื่อทางเทคนิคต่อท้ายคำธุรกิจ** — รูปแบบที่หลุดซ้ำ ๆ คือ "รุ่น-สี (ชื่อคอลัมน์)" / "Product Master (ชื่อตาราง)" ⇒ ห้ามวงเล็บคำที่ขึ้นต้น `ai.` หรือ snake_case ต่อท้ายคำธุรกิจ (2) 🧮 **กระทบยอดก่อนส่ง** — ผลรวมของแถวในตารางต้องเท่ากับยอดรวมที่เขียน ถ้าไม่ตรงให้หาสาเหตุ/ระบุขอบเขต/แก้ตัวเลข และห้ามสร้างกลุ่ม "อื่น ๆ" ที่ยอดเกินส่วนที่เหลือ (เคสจริง: ตารางรายแบรนด์บวกได้ 27,141 แต่ยอดที่เขียน 26,541)
- **v1.1.11**: ตัดชื่อคอลัมน์ออกจาก **ประโยคกฎ** 29 บรรทัดใน 14 ไฟล์ (เหลือไว้เฉพาะใน SQL/mapping ที่ต้องใช้เขียน query) เพราะโมเดลลอกคำจากประโยคกฎไปพิมพ์ในคำตอบ · และ `product-agent` สั่งห้ามถามกลับสำหรับ "มีกี่รุ่น"/"จำนวนรุ่น"/"กี่รุ่น" โดยตรง — ให้ตอบจำนวนรุ่น-สีทันที ถ้าจะถามให้ถามเรื่องขอบเขต (ทั้งระบบ vs กรองแบรนด์/หมวด) แทน
- **v1.1.10**: แก้ root cause ของการเปิดไส้ใน: **template footer ในไฟล์เองมีคำต้องห้าม** — ลบ "(Synapse)" ออกจาก footer ทุกจุด (12 จุดใน 5 ปลั๊กอิน) เพราะโมเดลลอกตาม template ของไฟล์ · และย้ายกฎ 🙈 ห้ามพิมพ์ชื่อตาราง/คอลัมน์/tool/SQL ขึ้นเป็น **ข้อแรกสุดของบล็อกกฎ** ในทุก skill (จากเดิมอยู่ข้อ 6) ให้ความสำคัญสูงสุด
- **v1.1.9**: เพิ่มการตีความตามที่ผู้ใช้เลือก: **ถามกลับเฉพาะเมื่อกำกวมจริง** — "มีกี่รุ่น"/"จำนวนรุ่น" (ระบุหน่วยแล้ว) ตอบเป็นรุ่น-สีได้เลย · ที่ต้องถามคือ "จำนวน/กี่/เท่าไหร่" ที่ไม่ระบุหน่วย หรือคำถามที่ขาดช่วงเวลา/มิติที่จำเป็น — ระบุตัวอย่างทั้งสองฝั่งไว้ในบล็อกกฎทุก skill
- **v1.1.8**: ประกาศ **`AskUserQuestion`** ใน frontmatter `tools:` ของทุก skill ที่มีรายการ tools อยู่แล้ว (34 ไฟล์) ตามที่ผู้ใช้เลือก — เพื่อให้เรียก tool ได้แน่นอนเมื่อต้องถามกลับ · ไฟล์ที่ไม่มี `tools:` (artifact-creator, email-digest, email-template, generate-srs) ไม่เติม key ใหม่ เพราะการสร้าง allowlist ขึ้นมาอาจตัด tool MCP อื่นของสกิลนั้น · แก้ frontmatter ที่พังจริง 2 ไฟล์: `sales-agent` (บรรทัด note หลุดเข้าไปใน description block จน YAML พัง — ย้ายไปไว้ในเนื้อไฟล์) และ `ms-excel` (description เป็นบรรทัดเดียวมี ": " ทำให้ YAML ไม่ผ่าน — เปลี่ยนเป็น folded block) ⇒ ตอนนี้ frontmatter ทั้ง 38 ไฟล์ parse ผ่านหมด
- **v1.1.7**: เปลี่ยนกฎ "ห้ามเปิดเผยภายใน" จากรายชื่อคำ (ซึ่งโมเดลลอกคำจากไฟล์มาพิมพ์เอง) เป็น **เกณฑ์จับคำ** — ห้ามคำที่ขึ้นต้น `ai.` · ลงท้าย `_synapse`/`_count`/`_key`/`_model`/`_color`/`_quantity` · ชื่อฟังก์ชัน SQL · snake_case · ชื่อ tool พร้อมเตือนให้ตรวจซ้ำก่อนส่ง (รวม Insight + footer) · เพิ่ม check นี้เข้า Final Validation ของทุกไฟล์แม่ (product/inventory/sales/crm/target + business-overview §7)
- **v1.1.6**: เพิ่มกฎ 🔢 **หน่วยต้องตรงประเภท** (SKU ≠ ชิ้น · รุ่น-สี ≠ ชิ้น — ห้ามเขียน "SKU 126,395 ชิ้น") และ **ตัวเลขที่นับได้ต้องเป็นค่าจริง (COUNT(DISTINCT)) ไม่ใช่ค่าประมาณ (APPROX_)** เพราะพบเคสจริงที่ตอบ 32,147 (ค่าประมาณ) ขณะที่ค่าจริงคือ 31,418 = คลาด 2.3% และคำตอบเดียวกันให้เลขไม่ตรงกันคนละรอบ · `product-agent` เพิ่มกฎสัดส่วน: ต้องใช้เศษและส่วนขอบเขตเดียวกัน (เคสจริง "MC = 53.8% ของทั้งหมด" มาจาก 17,291÷32,147 คนละขอบเขต ที่ถูกคือ 65% ในบรรดาที่ระบุแบรนด์)
- **v1.1.5**: เพิ่ม **รายการคำต้องห้าม** ในบล็อกกฎทุก skill — ห้ามปรากฏในคำตอบที่ผู้ใช้เห็นเด็ดขาด: `ai.dim_article` · `ai.fact_*` · `Article_Key` · `Article_Model` · `Article_Model_Color` · `item_code` · `model_color` · `sku_count` · `model_color_count` · ชื่อ tool/MCP · SQL พร้อมคำธุรกิจที่ให้ใช้แทน (จำนวน SKU / จำนวนรุ่น (รุ่น-สี) / จำนวนชิ้น · "ข้อมูลสินค้าในระบบ" · footer = แหล่งกว้าง + as-of) — เพราะ agent ยังพิมพ์ชื่อคอลัมน์ในตารางคำตอบแม้มีกฎห้ามแล้ว
- **v1.1.4**: เพิ่มบรรทัดบังคับในบล็อกกฎทุก skill: 🚫 ห้ามพิมพ์ชื่อตาราง/คอลัมน์/tool/SQL ในคำตอบที่ผู้ใช้เห็น **รวมทั้งกล่อง Insight และ Data Footer** · แก้ความขัดแย้ง "มีกี่รุ่น": คำว่า "รุ่น" = หน่วยที่ระบุแล้ว ⇒ ตอบเป็นรุ่น-สีได้เลย ไม่ต้องถามกลับ (ฝั่ง sales/pricing แก้ให้ตรงกับ product/inventory) · `stock-health` เพิ่มวลีนำทางจำนวน ("สต็อกมีกี่รุ่น-สี") · `assortment-summary` เตือนว่า "รวม" ของตาราง ≠ ยอดทั้ง master
- **v1.1.3**: เวลาถามกลับ/ยืนยันกับผู้ใช้ ให้เรียก tool **`AskUserQuestion`** เสมอ (ตัวเลือก 2–4 ข้อที่เลือกได้จริง · header สั้น + คำถามชัด) — 🚫 ห้ามพิมพ์คำถามลอย ๆ ในคำตอบ · ทั้ง 38 skill มีข้อกำหนดนี้ในบล็อกกฎ และไฟล์แม่ของแต่ละปลั๊กอินมีสเปกวิธีเรียก · ตัวอย่าง "ถาม: ..." ในไฟล์ = เนื้อหาที่ใส่ใน tool call
- **v1.1.2**: ย้ำกฎ **ห้ามเดาข้อมูลมาตอบ** (ใช้กับทุก runtime โดยเฉพาะ Claude Desktop / Cowork) ใน **ทุก skill** ของปลั๊กอิน — ทุกตัวเลข/ข้อเท็จจริงต้องมาจากผลการเรียก tool จริงในบทสนทนาและอ้างอิงกลับได้ · เรียกแล้วไม่พบข้อมูลให้ตอบว่า "ไม่พบข้อมูล" ตามจริง (แยกจาก 0) · ห้ามเดา/ประมาณ/แต่งตัวเลข/ตอบจากความจำของโมเดล
- **v1.1.1**: กฎการนับจำนวน (รุ่น = รุ่น-สี · ถามกลับเมื่อไม่ระบุหน่วย · ระบุหน่วยทุกครั้ง) + เพิ่มสูตรนับ SKU/รุ่น-สี ใน §6 (ต้อง join `dim_article` บน `Article_Key`)
**v1.0.0** — เริ่มต้น: CRM/member domain แยกจาก sales (domain ใหม่)

## Skills

| Skill | Role | หน้าที่ |
|-------|------|---------|
| `crm-agent` | CRM & Member Agent | กฎกลาง, tool priority, anchor, caveats ข้อมูล (shared foundation) |
| `member-segmentation` | CRM Segmentation Analyst | member by channel/product, frequency segments, top members, demographic (tier/gender/generation) |
| `member-discount` | Member Benefits Analyst | ส่วนลดสมาชิก (CRM discount) + การคืนสินค้า (return analysis) |

## Architecture

```
skills/
├── crm-agent/            ← SKILL.md หลัก (rules, tool priority, anchor, caveats)
├── member-segmentation/  ← #[[file:../crm-agent/SKILL.md]] + role prompt
└── member-discount/      ← #[[file:../crm-agent/SKILL.md]] + role prompt
```

## MCP Tools (Synapse — server: `synapse-crm`)

| Tool | Description |
|------|-------------|
| `max_member_date_synapse` | Anchor: max Sold_Date + FY ranges (เรียกก่อนเสมอ) |
| `member_crm_schema_cheatsheet_synapse` | Schema ของ fact + dims (ก่อน raw query) |
| `member_kpi_overview_synapse` | KPI ภาพรวม: net sales, qty, tickets, members, ATV, CRM discount |
| `member_by_channel_synapse` | Member sales แยก channel / channel_text / branch / customer_group_s2_text — กลุ่มรูปแบบร้าน/กลุ่มลูกค้า (own shop, concession, ecommerce, credit, consignment) ไม่ใช่ข้อมูลประชากรของสมาชิก |
| `member_by_product_synapse` | Member sales แยก category / brand / gender / aging / sales_type |
| `member_frequency_synapse` | Purchase-frequency segments (1 / 2-3 / 4-10 / 11+) |
| `member_top_members_synapse` | Top members (RFM) จัดอันดับตาม net sales |
| `member_discount_synapse` | CRM discount แยก discount_code / channel |
| `member_ticket_atv_synapse` | Ticket / ATV / UPT แยก channel / branch / month |
| `member_return_analysis_synapse` | การคืนสินค้า (return) + return rate |
| `member_by_demographic_synapse` | Member แยก tier (join silver CRM master) — gender/generation ใช้ lifecycle แทนได้ |
| `member_lifecycle_synapse` | ลูกค้าใหม่/เก่า, tenure, cohort, gender/generation (native `[ai]`) |
| `member_basket_synapse` | Basket/UPT/ATV, member vs non-member, promotion participation |
| `member_promotion_synapse` | Line-level discount code + member share (ไม่มีชื่อแคมเปญ) |
| `member_sales_agent_synapse` | Raw T-SQL (SELECT/WITH) — fallback |

## Data Source

- `ai.fact_sales_with_crm` — 1 แถวต่อ invoice line item; มี `Customer_Code` (member identity) + `Code` (invoice key) + `Sequence` (line); ครอบคลุม 2026-09-19 ถึงปัจจุบัน (~1.48M rows, 69 วัน)
- joins: `ai.dim_article` (Article_Key), `ai.dim_branch` (Branch_Code_Key), `silver.crm_member_profile` / `silver.crm_bigdata_member` (tier — demographic)

## ข้อควรระวัง (ข้อมูล)

1. **ตารางคือยอดขายทั้งหมด (member + non-member)** — `Customer_Code` ว่างในแถวที่ไม่ผูกสมาชิก; อ่านสัดส่วนจริงจาก tool → member vs non-member แยกได้
2. **Member penetration ต่างกันตาม channel** — ดู **OFFLINE / ONLINE** จาก `main_channel`; platform TIKTOK/SHOPEE/LAZADA ไม่มีในคอลัมน์นี้ (ต้องใช้ `dim_branch.Channel_Store_Sub_2`)
3. **ไม่มี YoY** — ตารางเริ่ม 2026-09-19 (69 วัน) → ยังไม่มี base ปีก่อน
4. **ไม่มี COGS** → ไม่มี margin% แบบ COGS; `Margin` มีบน fact row แต่ต้องตรวจนิยามก่อนใช้
5. ครอบคลุม **596 สาขา / 76 จังหวัด** (เกือบทั้งประเทศ) — แต่ยังเป็นคนละ population กับ Sales Out
6. **คำถามรายคน** — รหัสลูกค้าเป็น exact identifier: `M2603-013482` ≠ `M2502-013482` → ห้ามใช้ LIKE/prefix match; รูปแบบที่พบมี `M` + YYMM + `-` + เลข 6 หลัก และ `MC` + YYYYMM + `-` + `M` + เลข 6 หลัก

## Usage

- "ใครคือลูกค้าของเรา / สมาชิกซื้อบ่อยแค่ไหน" → `member-segmentation`
- "ลูกค้าใหม่ vs เก่า / tenure / ยังซื้ออยู่ไหม" → `member-segmentation` (`member_lifecycle_synapse`)
- "UPT / ขนาดตะกร้า / member vs non-member" → `member-segmentation` (`member_basket_synapse`)
- "ส่วนลดสมาชิกเท่าไหร่ / คืนสินค้าเยอะไหม" → `member-discount`
- "โปร/discount code ที่สมาชิกใช้" → `member-discount` (`member_promotion_synapse`)
- "ลูกค้า M2603-013482 มียอดซื้อเท่าไหร่" → `crm-agent` (สมาชิกรายคน — exact match รหัสลูกค้า)
