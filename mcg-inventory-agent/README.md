# MCG Inventory Agent

MC Group Inventory Analyst Agent plugin for Claude Code / Cowork.

ถามข้อมูลสินค้าคงคลัง (stock on hand, aging, PO, STO) ด้วยภาษาธรรมชาติ (Thai/English) ผ่าน Synapse MCP tools.

> 📌 **ศัพท์ MCG:** การสั่งซื้อเข้า/PO = **"Sales In"** (skill `po-intake`) · ยอดขาย = **"Sales Out"** → ใช้ `mcg-sales-agent`

## Version

**v1.3.22** — sync PO/STO กับ schema จริงของ `fact_po_sto`
- **v1.3.22**: แยก PO/STO ด้วย `PO_No` prefix (`41%` = PO, `80%` = STO) แทน `Item_Category`; ค้างส่งใช้ `Still_To_Delivery_Quantity` แทน `Open_Quantity`; completed ใช้ `Flag_PO_All_Completed` แทน `Delivery_Completed`; ตัด group_by `delivery_completed` / `approve_status` ที่ tool ไม่รองรับแล้ว

**v1.3.21** — กวาดค่าที่ปักไว้ (live values) ออกจากกฎ + เติม guard ให้บล็อกหลักฐาน
- **v1.3.21**: กวาดค่าที่ปักไว้ในประโยคกฎออกทั้งปลั๊กอิน (2026-10-05): ถอดเลขที่เปลี่ยนได้ออกจากข้อความ — เศษเหลือของ `Delivery_Completed = 'X'` · ความไวของ "เลยกำหนด" ต่อ as_of · สัดส่วนสี aging ในกลุ่ม "ไม่มีขาย 90 วัน" · จำนวนสาขาในเคส T3 (ทั้ง `inventory-agent` และ `stock-health`) ⇒ เปลี่ยนเป็นข้อความที่ไม่ผูกตัวเลข ("เศษเหลือแทบเป็นศูนย์" · "เปลี่ยนได้มาก" · "ส่วนใหญ่เป็นสี GREEN · RED+PURPLE เป็นสัดส่วนน้อย" · "กระจายหลายสาขา") พร้อมสั่ง **อ่านค่าจริงจาก tool** ทุกครั้ง ตามหลักการที่บันทึกไว้แล้วว่า **กฎต้องไม่ปักค่าที่เปลี่ยนได้**
- **v1.3.21**: บล็อกหลักฐานที่เดิมมีวันที่แต่ **ไม่มี guard** เติม caption `📌 หลักฐาน ณ <วันที่> (ค่าชั่วขณะ — ห้ามนำไปตอบ)` ใต้หัวข้อ — §5.7 (ก) ของค้าง/RED PURPLE · (ค) แนวโน้ม 3 เดือน · (ง) YoY รายเดือน · (จ) PO ค้างส่ง · (ฉ) ของค้างตามยอดขาย และตาราง vendor prefix + ยอดกระทบยอด Factory≡STO ของ `po-analysis` — **คงตัวเลขไว้เพราะเป็นหลักฐาน** แต่ห้ามนำไปตอบ (lint ข้ามทั้งบล็อกเมื่อ caption มีทั้งวันที่และ guard)
- **v1.3.21**: **เจตนาคงไว้** — อัตราส่วนที่บรรยาย "รูปร่างของบั๊ก" ไม่ใช่ค่าธุรกิจ จึงไม่แตะ: `~42%` / `~239%` (PO/STO พองถ้าไม่กรอง `Item_Category`) ใน `inventory-agent` และ `~28%` ใน `po-intake` · lint ยังรายงานบรรทัดเหล่านี้ตามที่บันทึกเป็น known false positive (advisory by default)
- **v1.3.21**: เก็บตก **ตัวเลขที่เป็น "จำนวน" ซึ่ง lint มองไม่เห็น** (แพตเทิร์นของตัวตรวจไม่ครอบคลุม count ล้วน) — `inventory-agent:677` และ `stock-health:125` เลิกเขียนรหัสรวม `999999` ว่าใช้ร่วม **1,070 สาขา (1,065 หน้าร้าน OFFLINE)** ⇒ "ใช้ร่วมกันหลายสาขา ส่วนใหญ่เป็นหน้าร้าน OFFLINE — อ่านจำนวนจริงจาก tool" (จำนวนสาขาเป็นค่าที่ธุรกิจสั่งไม่ให้ปักไว้) · `inventory-agent:260` snapshot `2026-09-22` เติม guard `🚫 ห้ามนำตัวเลขในบล็อกนี้ไปตอบ` ให้ครบวันที่+guard
- **v1.3.21**: หมายเหตุเวอร์ชัน — `plugin.json` เดิมค้างที่ 1.3.19 ขณะที่ README บันทึก 1.3.20 ไว้แล้ว (การเปลี่ยน "ภูมิภาค" เมื่อ 2026-09-30 ไม่ได้ bump manifest) ⇒ ตั้งเป็น **1.3.21** ให้ตรงกับ entry ใหม่และกลับมา sync กับ README

**v1.3.20** — ภูมิภาค: กระทบยอดก่อนรายงาน + ป้ายภูมิภาคจาก branch master
- **v1.3.20**: ปิดเคส "ยอดขายแยกภาค" (2026-09-30): (1) 🧮 **กระทบยอดก่อนรายงาน** — ผลรวมของแถวในตารางต้องเท่ากับยอดรวมทั้งบริษัทที่ tool เดียวกันคืน ถ้าไม่เท่าให้ **สงสัย join ซ้ำแถว (fan-out) / grain ผิด เป็นอันดับแรก** แล้วห้ามรายงานตัวเลขนั้น (เคสจริง 2026-09-30: ตารางภูมิภาคสูงกว่ายอดจริงหลายสิบเท่า ขณะที่ตารางจังหวัดในคำตอบเดียวกันกลับถูก — 🚫 ไม่บันทึกตัวเลขจริงไว้ในไฟล์ เพราะข้อมูลเปลี่ยนทุกวัน) — เพิ่มถ้อยคำนี้ในบล็อกกฎของ **ทั้ง 38 ไฟล์** (27 สกิลลูก + 11 ไฟล์แม่) (2) 🗺️ **ป้ายภูมิภาคต้องมาจาก branch master เท่านั้น** — ห้ามใช้ป้ายภูมิภาค "ต่อแถว" ของตารางยอดขาย (มีชื่อเก่า/ใหม่ปนกัน ⇒ แถวที่ยังติดชื่อเก่าอ่านเป็น "ยอดตกก้อนใหญ่" ทั้งที่ไม่มีอะไรหาย) · `sales-agent` §6 เขียนวิธีจัดกลุ่มใหม่ (branch master + `DISTINCT ON` กัน fan-out) · `channel-regional` เพิ่มบล็อกกฎเดียวกัน (3) 🚫 **ห้ามวางชื่อเก่าและชื่อใหม่ในตารางเดียวกัน** (แม้มี footnote) ให้แยกตาราง + กำกับว่าเทียบข้ามชุดไม่ได้ (4) ⏱️ **จำกัดการเรียก tool ≤ 4–6 ครั้งต่อคำถาม** และถ้าผู้ใช้ถาม "เสร็จยัง" ให้สรุปเท่าที่มีทันที ไม่ยิง query ต่อเงียบ ๆ (5) tool ฝั่ง Postgres `regional_sales_yoy` เปลี่ยนไปจัดกลุ่มด้วย **ป้ายภูมิภาคจาก branch master** (join `dim_branch` แบบ `DISTINCT ON branch_code` กัน join ซ้ำแถว) แทนป้ายต่อแถวเดิม
- **v1.3.19**: - **v1.3.19**: ปิดเคส "ยอดหาย 2.9M" ตามที่ธุรกิจสั่ง: กำหนด **แหล่งมาตรฐานของยอดขาย = "Sales Out" จาก mcg-sales** ในกฎของทุกสกิล (38 ไฟล์) — ถ้าใช้หลายแหล่งต้องเรียกชื่อเป็นภาษาธุรกิจ ("Sales Out (mcg-sales)" · "ยอดขายบริษัท (invoice)") และ **ห้ามพิมพ์ชื่อตาราง/ระบบในคำตอบหรือ footer** (เคสจริง: footer หลุด `mcg_aiplatform_sales` และคำตอบสลับระหว่างฝั่ง invoice 294.02M กับ Sales Out 296.94M) · `target-achievement` เพิ่มกฎ: ยอดขายจริงสำหรับเทียบเป้าใช้ Sales Out + กฎ VAT (เป้า incl VAT vs Sales Out excl VAT ต้องกำกับฐาน) + ห้ามสลับแหล่งกลางคำตอบ + ทุกตารางใช้ช่วงวันที่เดียวกับ Headline
- **v1.3.18**: ใช้ข้อเสนอ P6: เพิ่ม **trigger eval ให้ครบ 38/38 สกิล** (เดิมมีแค่ 5 ของ inventory) — รวม **655 เคส** (positive 427 · negative 228) · ตรวจแล้ว: JSON ถูกต้องทุกไฟล์ · ไม่มีคำถามซ้ำในไฟล์ · **ไม่มีวลีใดเป็น positive ของมากกว่า 1 สกิล** (ข้อกำหนดสำคัญของการทดสอบ routing) · วลี negatives อ้างสกิลพี่น้อง/ข้ามโดเมนตามจริง · ไม่มีชื่อคอลัมน์/ตาราง/SQL/ตัวเลขสมมติในคำถาม
- **v1.3.17**: ใช้ข้อเสนอ P1: ย่อบล็อกกฎใน **27 สกิลลูก** จาก ~21 บรรทัด (8 KB) → 5 บรรทัด (~1.4 KB) โดย **คงกฎที่ใช้งานจริงครบทุกข้อ** (ห้ามเดา · ห้ามเปิดไส้ใน + เกณฑ์จับคำ + footer · หน่วย/ถามกลับ/ค่าจริง · กระทบยอด + ตัวอย่างห้ามใช้ตอบ) แล้วชี้ไปที่ "§1 ของ skill แม่" ซึ่ง include อยู่แล้ว ⇒ ไฟล์แม่ 6 ไฟล์และไฟล์ที่ไม่มี include (5 ไฟล์ office/software) ยังพกฉบับเต็มไว้
- **v1.3.16**: แก้ตามผลรีวิวความซ้ำ: (1) **ฐานสต็อก** — `business-overview` สอนให้ใช้ Stock_Total_* และห้าม Stock_Quantity ซึ่ง **ตรงข้ามกับกฎธุรกิจ** (คงเหลือ = Stock_Quantity) ⇒ แก้ให้ตรง inventory-agent (2) **footer 3 จุดยังพิมพ์ชื่อตาราง** `mcg_aiplatform_sales` (ขัดกฎห้ามเปิดไส้ใน) ⇒ เปลี่ยนเป็น "Sales Out (Postgres)" (3) **schema ปลดระวาง** `gold`/`silver` ในตารางแหล่งข้อมูล ⇒ `ai` (4) บล็อกกฎของ `sales-agent` ถูกตัดขาดกลาง (มีบรรทัดลอยแทรก) ⇒ ต่อกลับเป็นบล็อกเดียว (5) `generate-srs` เพิ่ม `AskUserQuestion` ใน allowed-tools (เดิมกฎสั่งให้เรียกแต่ tool ไม่อยู่ใน allowlist) (6) ตัวอย่าง "หน่วยผิด" ในบล็อกทุกไฟล์ใช้เลขจริง 126,395/31,418 ⇒ เปลี่ยนเป็นเลขสมมติ (7) เติมสถานะล่าสุดของตารางรายวันใน business-overview
- **v1.3.15**: `inventory-agent` ปรับข้อความ "สำเนานิยาม" ให้สอดคล้องกับข้อห้ามที่อยู่ถัดลงมา — ระบุชัดว่าเป็นเอกสารอ้างอิง ห้ามรันเอง
- **v1.3.14**: เพิ่ม 2 กฎจากเคสจริงรอบล่าสุด: (1) 🚫 **ห้ามวงเล็บชื่อทางเทคนิคต่อท้ายคำธุรกิจ** — รูปแบบที่หลุดซ้ำ ๆ คือ "รุ่น-สี (ชื่อคอลัมน์)" / "Product Master (ชื่อตาราง)" ⇒ ห้ามวงเล็บคำที่ขึ้นต้น `ai.` หรือ snake_case ต่อท้ายคำธุรกิจ (2) 🧮 **กระทบยอดก่อนส่ง** — ผลรวมของแถวในตารางต้องเท่ากับยอดรวมที่เขียน ถ้าไม่ตรงให้หาสาเหตุ/ระบุขอบเขต/แก้ตัวเลข และห้ามสร้างกลุ่ม "อื่น ๆ" ที่ยอดเกินส่วนที่เหลือ (เคสจริง: ตารางรายแบรนด์บวกได้ 27,141 แต่ยอดที่เขียน 26,541)
- **v1.3.13**: ตัดชื่อคอลัมน์ออกจาก **ประโยคกฎ** 29 บรรทัดใน 14 ไฟล์ (เหลือไว้เฉพาะใน SQL/mapping ที่ต้องใช้เขียน query) เพราะโมเดลลอกคำจากประโยคกฎไปพิมพ์ในคำตอบ · และ `product-agent` สั่งห้ามถามกลับสำหรับ "มีกี่รุ่น"/"จำนวนรุ่น"/"กี่รุ่น" โดยตรง — ให้ตอบจำนวนรุ่น-สีทันที ถ้าจะถามให้ถามเรื่องขอบเขต (ทั้งระบบ vs กรองแบรนด์/หมวด) แทน
- **v1.3.12**: แก้ root cause ของการเปิดไส้ใน: **template footer ในไฟล์เองมีคำต้องห้าม** — ลบ "(Synapse)" ออกจาก footer ทุกจุด (12 จุดใน 5 ปลั๊กอิน) เพราะโมเดลลอกตาม template ของไฟล์ · และย้ายกฎ 🙈 ห้ามพิมพ์ชื่อตาราง/คอลัมน์/tool/SQL ขึ้นเป็น **ข้อแรกสุดของบล็อกกฎ** ในทุก skill (จากเดิมอยู่ข้อ 6) ให้ความสำคัญสูงสุด
- **v1.3.11**: เพิ่มการตีความตามที่ผู้ใช้เลือก: **ถามกลับเฉพาะเมื่อกำกวมจริง** — "มีกี่รุ่น"/"จำนวนรุ่น" (ระบุหน่วยแล้ว) ตอบเป็นรุ่น-สีได้เลย · ที่ต้องถามคือ "จำนวน/กี่/เท่าไหร่" ที่ไม่ระบุหน่วย หรือคำถามที่ขาดช่วงเวลา/มิติที่จำเป็น — ระบุตัวอย่างทั้งสองฝั่งไว้ในบล็อกกฎทุก skill
- **v1.3.10**: ประกาศ **`AskUserQuestion`** ใน frontmatter `tools:` ของทุก skill ที่มีรายการ tools อยู่แล้ว (34 ไฟล์) ตามที่ผู้ใช้เลือก — เพื่อให้เรียก tool ได้แน่นอนเมื่อต้องถามกลับ · ไฟล์ที่ไม่มี `tools:` (artifact-creator, email-digest, email-template, generate-srs) ไม่เติม key ใหม่ เพราะการสร้าง allowlist ขึ้นมาอาจตัด tool MCP อื่นของสกิลนั้น · แก้ frontmatter ที่พังจริง 2 ไฟล์: `sales-agent` (บรรทัด note หลุดเข้าไปใน description block จน YAML พัง — ย้ายไปไว้ในเนื้อไฟล์) และ `ms-excel` (description เป็นบรรทัดเดียวมี ": " ทำให้ YAML ไม่ผ่าน — เปลี่ยนเป็น folded block) ⇒ ตอนนี้ frontmatter ทั้ง 38 ไฟล์ parse ผ่านหมด
- **v1.3.9**: เปลี่ยนกฎ "ห้ามเปิดเผยภายใน" จากรายชื่อคำ (ซึ่งโมเดลลอกคำจากไฟล์มาพิมพ์เอง) เป็น **เกณฑ์จับคำ** — ห้ามคำที่ขึ้นต้น `ai.` · ลงท้าย `_synapse`/`_count`/`_key`/`_model`/`_color`/`_quantity` · ชื่อฟังก์ชัน SQL · snake_case · ชื่อ tool พร้อมเตือนให้ตรวจซ้ำก่อนส่ง (รวม Insight + footer) · เพิ่ม check นี้เข้า Final Validation ของทุกไฟล์แม่ (product/inventory/sales/crm/target + business-overview §7)
- **v1.3.8**: เพิ่มกฎ 🔢 **หน่วยต้องตรงประเภท** (SKU ≠ ชิ้น · รุ่น-สี ≠ ชิ้น — ห้ามเขียน "SKU 126,395 ชิ้น") และ **ตัวเลขที่นับได้ต้องเป็นค่าจริง (COUNT(DISTINCT)) ไม่ใช่ค่าประมาณ (APPROX_)** เพราะพบเคสจริงที่ตอบ 32,147 (ค่าประมาณ) ขณะที่ค่าจริงคือ 31,418 = คลาด 2.3% และคำตอบเดียวกันให้เลขไม่ตรงกันคนละรอบ · `product-agent` เพิ่มกฎสัดส่วน: ต้องใช้เศษและส่วนขอบเขตเดียวกัน (เคสจริง "MC = 53.8% ของทั้งหมด" มาจาก 17,291÷32,147 คนละขอบเขต ที่ถูกคือ 65% ในบรรดาที่ระบุแบรนด์)
- **v1.3.7**: เพิ่ม **รายการคำต้องห้าม** ในบล็อกกฎทุก skill — ห้ามปรากฏในคำตอบที่ผู้ใช้เห็นเด็ดขาด: `ai.dim_article` · `ai.fact_*` · `Article_Key` · `Article_Model` · `Article_Model_Color` · `item_code` · `model_color` · `sku_count` · `model_color_count` · ชื่อ tool/MCP · SQL พร้อมคำธุรกิจที่ให้ใช้แทน (จำนวน SKU / จำนวนรุ่น (รุ่น-สี) / จำนวนชิ้น · "ข้อมูลสินค้าในระบบ" · footer = แหล่งกว้าง + as-of) — เพราะ agent ยังพิมพ์ชื่อคอลัมน์ในตารางคำตอบแม้มีกฎห้ามแล้ว
- **v1.3.6**: เพิ่มบรรทัดบังคับในบล็อกกฎทุก skill: 🚫 ห้ามพิมพ์ชื่อตาราง/คอลัมน์/tool/SQL ในคำตอบที่ผู้ใช้เห็น **รวมทั้งกล่อง Insight และ Data Footer** · แก้ความขัดแย้ง "มีกี่รุ่น": คำว่า "รุ่น" = หน่วยที่ระบุแล้ว ⇒ ตอบเป็นรุ่น-สีได้เลย ไม่ต้องถามกลับ (ฝั่ง sales/pricing แก้ให้ตรงกับ product/inventory) · `stock-health` เพิ่มวลีนำทางจำนวน ("สต็อกมีกี่รุ่น-สี") · `assortment-summary` เตือนว่า "รวม" ของตาราง ≠ ยอดทั้ง master
- **v1.3.5**: เวลาถามกลับ/ยืนยันกับผู้ใช้ ให้เรียก tool **`AskUserQuestion`** เสมอ (ตัวเลือก 2–4 ข้อที่เลือกได้จริง · header สั้น + คำถามชัด) — 🚫 ห้ามพิมพ์คำถามลอย ๆ ในคำตอบ · ทั้ง 38 skill มีข้อกำหนดนี้ในบล็อกกฎ และไฟล์แม่ของแต่ละปลั๊กอินมีสเปกวิธีเรียก · ตัวอย่าง "ถาม: ..." ในไฟล์ = เนื้อหาที่ใส่ใน tool call
- **v1.3.4**: `stock-health` Step 2 ระบุ `model_color_count` = จำนวนรุ่น-สี (ใช้ตอบ "สต็อกมีกี่รุ่น-สี") และห้ามใช้ `sku_count` ตอบคำถามนั้น · ลบตัวอักษรจีนที่หลุด + ปรับข้อความตารางรายวันให้ตรงวันจริง
- **v1.3.3**: ย้ำกฎ **ห้ามเดาข้อมูลมาตอบ** (ใช้กับทุก runtime โดยเฉพาะ Claude Desktop / Cowork) ใน **ทุก skill** ของปลั๊กอิน — ทุกตัวเลข/ข้อเท็จจริงต้องมาจากผลการเรียก tool จริงในบทสนทนาและอ้างอิงกลับได้ · เรียกแล้วไม่พบข้อมูลให้ตอบว่า "ไม่พบข้อมูล" ตามจริง (แยกจาก 0) · ห้ามเดา/ประมาณ/แต่งตัวเลข/ตอบจากความจำของโมเดล
**v1.3.2** — กฎหน่วยจำนวน ("จำนวนรุ่น" = รุ่น-สี) + กฎ **"รับของเข้า → ตอบจำนวนชิ้น"**: ตอบ GR Qty เป็นตัวเลขหลัก ไม่ยกมูลค่าขึ้นนำ · `po-intake` ปรับ Headline/ตารางให้เป็นชิ้น + มีหน่วยทุกคอลัมน์ · tool ฝั่ง stock/PO/STO เพิ่ม `model_color_count` และเรียงตามจำนวนชิ้น

- **v1.3.1**: **ปลายทางโอน** เพิ่มขั้น **T3 (รุ่นเดียวกัน คนละสี)** ปิดช่องที่ตอบ "ไม่มีปลายทางโอน" ผิด ๆ (ตรวจ 2026-09-25: **17,212 คู่ / 310 รุ่น-สี** ที่ T1/T2 ว่างแต่ T3 เจอ) · ปลายทาง T3 ที่**ถือสีเดียวกันค้างอยู่จะถูกตัดออก** · เตือน **`Salesman_Employee_Code = 999999` ("OTHERS") ใช้ร่วม 1,070 สาขา** ⇒ "salesman เดียวกัน" ของกลุ่มนี้ไม่ใช่พื้นที่จริง ต้องกำกับ · **ห้ามเขียน query เองเพื่อกรองแคบกว่า tool** (เคสจริง: กรอง "ไม่เคยขาย ≥180 วัน" แล้วได้กลุ่มที่ไม่มีใครขายเลย ⇒ ตารางปลายทางว่างทั้งกระดาน) · ถ้าไม่มีปลายทางทั้ง T1–T3 **ต้องมีประโยค fallback (clearance / คืน vendor)** · ห้ามพิมพ์ชื่อตาราง/คอลัมน์ในคำตอบรวมทั้ง Data Footer
- **v1.3.0**: สต็อกมี **2 ฐาน** — default ของธุรกิจคือ**ฐานคงเหลือ** (`Stock_Quantity`) ตอบคู่กับ**ฐานรวมทั้งหมด** (`Stock_Total_*`) เสมอ · **"ของค้าง" นิยามใหม่ = ไม่มีขายที่ร้าน OFFLINE ≥30/60/90 วัน** (แยกจาก aging สี) และ **ต้องแนบตาราง Stock QTY by TOP 10 Model Color** ใน 3 คำถาม (ของค้างมีเยอะไหม / เงินจมในสต็อกเท่าไหร่ / ของค้างเกิน 6 เดือนมีไหม) · **PO ค้างส่ง = `Still_To_Delivery_*`** ไม่ใช่ `Open_Quantity` · เพิ่ม skill `po-analysis` (มุมรวม PO+STO) · แก้คำเตือน "ตารางรายวันล่าช้า" ซึ่งหมดจริงแล้ว (ข้อมูลถึง 2026-09-23)
- **v1.2.0**: ย้ายจาก `gold.script_stock_daily*` / `silver.sap_po` / `silver.sap_sto` ไป `ai.fact_MB52` / `ai.fact_sales_and_stock_daily` / `ai.fact_stock_month_ending` / `ai.fact_po_sto`; เพิ่มกฎต้อง filter `Item_Category` สำหรับ PO/STO
- **v1.1.0**: เพิ่ม freshness + validation rules
- **v1.0.0**: เริ่มต้น — inventory domain

## Skills

| Skill | Role | หน้าที่ |
|-------|------|---------|
| `inventory-agent` | Inventory Agent | กฎกลาง, tool priority, aging zones, snapshot rules (shared foundation) |
| `stock-health` | Stock Health Analyst | สต็อกคงเหลือปัจจุบันแยก aging/brand/region + สินค้าเสี่ยง clearance + ของค้าง/เงินจม + **ตารางบังคับ TOP 10 Model Color** |
| `stock-trend` | Inventory Planner | สต็อกย้อนหลัง time series + เปรียบเทียบช่วงเวลา |
| `po-intake` | Procurement Analyst | **Sales In** (PR/PO/GR/open qty) แยก vendor/สาขา + fulfillment — **PO เท่านั้น** |
| `sto-transfer` | Distribution Analyst | โอนย้ายสต็อกระหว่างสาขา + open transfer — **STO เท่านั้น** |
| `po-analysis` | Procurement & Transfer Analyst | **มุมรวม PO+STO** — ค้างส่ง, ตามรอบเวลา, Vendor Performance แยกชั้น PO/STO |

## Architecture

```
skills/
├── inventory-agent/    ← SKILL.md หลัก (rules, tool priority, aging, snapshot pinning)
├── stock-health/       ← #[[file:../inventory-agent/SKILL.md]] + role prompt
├── stock-trend/        ← #[[file:../inventory-agent/SKILL.md]] + role prompt
├── po-intake/          ← #[[file:../inventory-agent/SKILL.md]] + role prompt
├── sto-transfer/       ← #[[file:../inventory-agent/SKILL.md]] + role prompt
└── po-analysis/        ← #[[file:../inventory-agent/SKILL.md]] + role prompt (มุมรวม PO+STO)
```

แต่ละ skill ย่อย include กฎหลักผ่าน `#[[file:...]]` — แก้ที่เดียวมีผลทุก role.

## MCP Tools (Synapse — server: `synapse-inventory`)

| Tool | Description |
|------|-------------|
| `stock_on_hand_synapse` | สต็อกคงเหลือปัจจุบัน (auto-pin latest snapshot) แยก dimension |
| `stock_daily_trend_synapse` | สต็อกย้อนหลังตามช่วงเวลา |
| `po_summary_synapse` | Purchase Order (PR/PO/GR/open) |
| `sto_summary_synapse` | Stock Transfer Order |
| `stock_on_hand_yoy_synapse` | สต็อก YoY (snapshot ปัจจุบัน vs วันเดียวกันปีก่อน) |
| `po_summary_yoy_synapse` / `sto_summary_yoy_synapse` | PO / STO YoY (Apple-to-Apple) |
| `max_stock_date_synapse` / `max_po_date_synapse` | anchor date ของสต็อก / PO |
| `inventory_query_synapse` | Raw T-SQL (SELECT/WITH) — fallback |
| `describe_table_inventory_synapse` | Schema lookup |
| `search_columns_inventory_synapse` | Column search |

## Stock on Hand Measures (สต็อกคงเหลือ)

`stock_on_hand_synapse` คืน 4 measure มาตรฐานนี้:

**⚠️ สต็อกมี 2 ฐาน (basis) — ตอบคู่กันเสมอ** (ดู §5.2 ของ inventory-agent)

| ฐาน | จำนวน | ต้นทุน MV | ต้นทุน STD | ราคาขาย |
|-----|--------|-----------|------------|---------|
| **คงเหลือ** ← default ของธุรกิจ | `Stock_Quantity` | `Stock_Amount` | `Stock_Amount_Standard` | คำนวณ `Selling_Price × Stock_Quantity` |
| **รวมทั้งหมด** | `Stock_Total_Quantity` | `Stock_Total_Amount` | `Stock_Total_Amount_Standard` | `Stock_Total_Selling_Price` |

> ✅ สมการที่พิสูจน์แล้ว: `Stock_Total_Quantity` = `Stock_Quantity` + `Intransit_Quantity` + `Blocked_Quantity` (2026-09-22: 4,949,274 + 83,413 + 7,706 = **5,040,393**)
>
> ⚠️ `stock_on_hand_synapse` คืน **ฐานรวมทั้งหมด** — ถ้า user ถาม "สต็อกคงเหลือ" ต้องดึงฐานคงเหลือด้วย `inventory_query_synapse` (ถ้าไม่ จะเกินจริง 91,119 ชิ้น / +1.84%)
>
> ⚠️ `Stock_Total_*` มีเฉพาะ `ai.fact_MB52` และ `ai.fact_stock_month_ending` — `ai.fact_sales_and_stock_daily` **ไม่มี** → trend/YoY ทำได้เฉพาะ**ฐานคงเหลือ** (`Stock_Quantity` + `Stock_Amount_Standard`) ซึ่งตรงกับ default พอดี
>
> ✅ `stock_on_hand_yoy_synapse` **ใช้ได้แล้ว** (ตรวจ 2026-09-24) — เคยคืน `qty_curr` = 0 ตอนตารางรายวันหยุดที่ 2026-08-13 แต่ถูกเติมครบถึง 2026-09-23 แล้ว

## Data Sources

- `ai.fact_MB52` — สต็อกคงเหลือ snapshot ล่าสุด (วันเดียว) — current on-hand
- `ai.fact_sales_and_stock_daily` — สต็อกย้อนหลัง + ยอดขายรายวัน (ต้องมี date range)
- `ai.fact_stock_month_ending` — สต็อกสิ้นเดือน (2022-01 … 2026-08)
- `ai.fact_po_sto` — Purchase Order + Stock Transfer Order รวมตารางเดียว → แยกด้วย `Item_Category` (PO = `<> '7'`, STO = `= '7'`)

> อัปเดต: ย้ายจาก `gold.script_stock_daily*` / `silver.sap_po` / `silver.sap_sto` มาเป็น schema `[ai]` แล้ว (ตารางเดิมยังอยู่แต่เลิกใช้)

## Usage

- "สต็อกคงเหลือแยก aging" → `stock-health`
- "แนวโน้มสต็อก 30 วันล่าสุด" → `stock-trend`
- "Sales In / PO ค้างส่งจาก vendor ไหนบ้าง" → `po-intake`
- "การโอนสต็อกระหว่างสาขาเดือนนี้" → `sto-transfer`
- "PO+STO ค้างส่งรวมเท่าไหร่" / "vendor performance ทั้ง PO และ STO" → `po-analysis`
