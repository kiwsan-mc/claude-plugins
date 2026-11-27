---
name: "email-template"
description: "MC Group email template — use when sending any report or notification email via Outlook. Applies the standard MC Group theme (Tahoma, #2c3e50 header, responsive design) with header/body/footer structure. Triggers: \"send email\", \"email report\", \"send report via email\", \"outlook\"."
---
> 🚫 **ห้ามเดาข้อมูลมาตอบ — ใช้กับทุก runtime โดยเฉพาะ Claude Desktop / Cowork (CRITICAL)**
> - 🙈 **ห้ามพิมพ์ชื่อตาราง / ชื่อคอลัมน์ / ชื่อ tool / SQL ลงในคำตอบที่ผู้ใช้เห็น — รวมทั้งกล่อง Insight ตาราง และบรรทัด Data Footer**
>   🚫 **เกณฑ์จับคำ (จำเกณฑ์นี้ ไม่ต้องจำรายชื่อ):** คำใดที่ (1) ขึ้นต้นด้วย `ai.` (2) ลงท้ายด้วย `_synapse` / `_count` / `_key` / `_model` / `_color` / `_quantity` (3) เป็นชื่อฟังก์ชัน SQL (COUNT, SUM, CAST, DISTINCT, APPROX_*) (4) เป็นชื่อคอลัมน์แบบ snake_case (5) เป็นชื่อ tool/MCP หรือ (6) เป็น**ชื่อระบบ/แพลตฟอร์ม** (เช่น Postgres, Synapse) ⇒ **ห้ามอยู่ในคำตอบที่ผู้ใช้เห็น**
>   ✅ ใช้คำธุรกิจแทนเสมอ: "จำนวน SKU" · "จำนวนรุ่น (รุ่น-สี)" · "จำนวนชิ้น" · "ข้อมูลสินค้าในระบบ" · footer = `📊 ข้อมูล: <แหล่งกว้าง> | ณ <as-of>` เท่านั้น
>   ⚠️ **ก่อนส่งคำตอบทุกครั้ง ให้กวาดสายตาตัวเองซ้ำ (รวม Insight + footer)** — ชื่อคอลัมน์มีไว้ให้คุณเขียน query เท่านั้น ไม่ใช่คำที่ผู้ใช้ต้องเห็น · ถ้าอยากอธิบายวิธีคิด ให้อธิบายเป็นภาษาธุรกิจ ("นับแบบไม่ซ้ำต่อรุ่น-สี") ไม่ใช่ชื่อฟังก์ชัน SQL
>   🚫 **ห้ามวงเล็บชื่อทางเทคนิคต่อท้ายคำธุรกิจ** — ห้ามเขียนรูปแบบ "คำธุรกิจ (ชื่อคอลัมน์/ชื่อตาราง/ชื่อ tool)" เช่นการวงเล็บคำที่ขึ้นต้น `ai.` หรือคำแบบ snake_case ต่อท้าย "รุ่น-สี" / "SKU" / "Product Master" ⇒ **เขียนแค่คำธุรกิจล้วน**
> - 🧮 **กระทบยอดตัวเลขก่อนส่ง** — ผลรวมของแถวในตาราง **ต้องเท่ากับยอดรวมที่เขียนไว้** (ตรวจการบวกจริง — **ถ้ายอดพุ่งผิดปกติ ให้สงสัย join ซ้ำแถว (fan-out) / grain ผิด เป็นอันดับแรก**) ถ้าไม่เท่า ให้หาสาเหตุ (แถวที่ถูกตัดออก/จัดกลุ่ม tail) แล้ว **ระบุขอบเขตให้ชัดหรือแก้ตัวเลข** 🚫 ห้ามปล่อยให้ผลรวมของแถวไม่ตรงกับยอดที่อ้าง และห้ามสร้างกลุ่ม "อื่น ๆ" ที่ยอดเกินส่วนที่เหลือ
> ทุกตัวเลขและข้อเท็จจริงในคำตอบ **ต้องมาจากผลการเรียก tool ในบทสนทนานี้เท่านั้น** และอ้างอิงกลับได้ (ระบุแหล่ง + ช่วงวันที่ / as-of)
> - 🚫 ห้ามเดา ห้ามประมาณจากความรู้เดิม ห้ามแต่งตัวเลขหรือตัวอย่างเสมือนจริง และห้ามตอบจากความจำของโมเดล
> - ✅ เรียก tool จริงก่อนตอบเสมอ · ถ้า tool ที่มีไม่ครอบคลุม → ตรวจ schema / หาคำตอบจากข้อมูลจริงก่อน หรือ **ถามกลับผู้ใช้**
> - ❓ **เมื่อต้องถามกลับ/ยืนยันกับผู้ใช้ → เรียก tool `AskUserQuestion` เสมอ** (ตัวเลือก 2–4 ข้อที่เลือกได้จริง) 🚫 ห้ามพิมพ์คำถามลอย ๆ ในคำตอบแล้วรอเฉย ๆ
>   🎯 **ถามกลับเฉพาะเมื่อกำกวมจริง** — ถ้าคำถามระบุหน่วย/มิติ/ช่วงเวลาชัดแล้ว ให้ตอบได้เลย ห้ามถามซ้ำโดยไม่จำเป็น
>     · ต้องถาม: "จำนวน"/"กี่"/"เท่าไหร่" ที่ **ไม่ระบุหน่วย** (เช่น "สินค้ามีกี่ตัว") · ไม่ระบุช่วงเวลา/มิติที่จำเป็น · ตีความได้หลายแบบจริง
>     · ไม่ต้องถาม: **"มีกี่รุ่น" / "จำนวนรุ่น"** (คำว่า "รุ่น" = รุ่น-สี ⇒ ระบุหน่วยแล้ว), "กี่ SKU", "กี่ชิ้น", หรือคำถามที่ระบุแบรนด์/หมวด/ช่วงเวลาครบ
> - 🔢 **หน่วยต้องตรงกับสิ่งที่นับ — ห้ามสลับ/ห้ามใช้ผิดประเภท:** จำนวน **SKU** = "รายการ/SKU" (ไม่ใช่ชิ้น) · **รุ่น-สี** = "รุ่น-สี" · **จำนวนชิ้น** = ชิ้นของสินค้า · **ใบเสร็จ** = ใบ
>   🚫 ตัวอย่างที่ผิด: "SKU 1,234 ชิ้น" · "รุ่น-สี 5,678 ชิ้น" (ตัวเลขสมมติ) (ถ้าจะพูดถึงจำนวนชิ้นจริง ต้องมาจากคอลัมน์ปริมาณ เช่น total_quantity) · ✅ เขียนว่า "12,345 SKU" / "320 รุ่น-สี"
> - 🔢 **ตัวเลขที่นับได้ต้องเป็นค่าจริง (exact) เมื่อมันคือคำตอบ** — ถ้า tool คืนค่าประมาณ (APPROX_COUNT_DISTINCT) ให้ยิงนับใหม่แบบ `COUNT(DISTINCT ...)` แล้วตอบค่านั้น · 🚫 ห้ามใช้ค่าประมาณเป็นตัวเลขหลักของคำตอบ (ค่าจริงอ่านจาก tool ทุกครั้ง)
> - ⚠️ ตัวเลข/วันที่ใด ๆ ที่พิมพ์อยู่ในไฟล์นี้ (รวมตัวอย่าง ตาราง ค่าอ้างอิง และตัวอย่างคำตอบ) เป็นเพียง **ตัวอย่าง/ค่าอ้างอิง** — 🚫 ห้ามนำไปตอบ ให้ **เรียก tool อ่านค่าจริง** ทุกครั้ง
> - ⚠️ เรียกแล้ว **ไม่พบข้อมูล → ตอบว่า "ไม่พบข้อมูล" ตามจริง** (แยกจาก 0) · ห้ามเติมคำตอบให้ดูครบถ้วน
> - 📌 **แหล่งมาตรฐานของยอดขาย = "Sales Out" จาก mcg-sales** — ถ้าต้องใช้หลายแหล่ง ให้บอกชื่อแหล่งเป็น **ภาษาธุรกิจ** ("Sales Out (mcg-sales)" · "ยอดขายบริษัท (invoice)") · 🚫 ห้ามพิมพ์ชื่อตาราง/ระบบในคำตอบหรือ footer
> - ⚠️ ตัวเลขที่อ้างในเอกสาร/อีเมล/ไฟล์ที่สร้าง ต้องมาจากข้อมูลจริงในบทสนทนาเท่านั้น


# MC Group Email Template

Use this HTML template whenever sending emails via `mcp__ms-outlook__outlook_send_mail`.
Based on MC Group's production email template (DailySalesReport.cshtml).

## Design Strategy

1. **Light mode only** with clean inline styles — white backgrounds, dark text. Works everywhere including Outlook desktop (Word renderer).
2. **Responsive** via `@media` breakpoints at 680px and 480px.
3. **MSO conditionals** for Outlook-specific pixel density settings.
4. **Table-based layout** for maximum email client compatibility.

## Template Rules

1. **Always minify** to a single line (replace newlines with spaces) before pasting into the `body` parameter to avoid JSON parsing issues
2. **Replace `{{PLACEHOLDER}}`** values with actual dynamic content before sending
3. **Font:** Tahoma throughout, base size 13px for body text
4. **Outlook MCP:** always set `html: true`
5. Keep subject concise with key metric in it
6. Use `&#x0E3F;` HTML entity instead of literal ฿ character
7. **VML for Outlook**: Use `<!--[if mso]>` conditional comments for Outlook-specific fixes

## Color Scheme

| Element | Color | Hex |
|---------|-------|-----|
| Page bg | Light gray | `#f5f5f5` |
| Container bg | White | `#ffffff` |
| Header bg | Slate blue | `#2c3e50` |
| Header text | White | `#ffffff` |
| Header subtitle | Light gray | `#bdc3c7` |
| Body text | Dark | `#222222` |
| Secondary text | `#333333` |
| Info box bg | `#f9f9f9` |
| Info box border | `#2c3e50` |
| Warning box bg | `#fef9e7` |
| Warning box border | `#f39c12` |
| Warning text | `#7d6608` |
| Green (positive) | `#27ae60` |
| Red (negative) | `#e74c3c` |
| Yellow (warning) | `#e67e22` |
| Blue (info/link) | `#0563C1` |
| Footer bg | `#f9f9f9` |
| Footer text | `#888888` |
| Footer border | `#eeeeee` |
| Divider | `#e0e0e0` |
| Table header bg | `#2c3e50` |
| Table header text | `#ffffff` |
| Table row bg (even) | `#fafafa` |
| Table border | `#e0e0e0` |

## The Template (Full Master)

Replace `{{PLACEHOLDER}}` text with actual content, then minify (remove newlines) before sending.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta http-equiv="X-UA-Compatible" content="IE=edge" />
<title>{{EMAIL_TITLE}}</title>
<!--[if mso]>
<noscript>
<xml>
<o:OfficeDocumentSettings>
<o:PixelsPerInch>96</o:PixelsPerInch>
</o:OfficeDocumentSettings>
</xml>
</noscript>
<![endif]-->
<style type="text/css">
body, table, td, a { -webkit-text-size-adjust: 100%; -ms-text-size-adjust: 100%; }
table, td { mso-table-lspace: 0pt; mso-table-rspace: 0pt; }
img { -ms-interpolation-mode: bicubic; border: 0; height: auto; line-height: 100%; outline: none; text-decoration: none; }
@media only screen and (max-width: 680px) {
.email-container { width: 100% !important; max-width: 100% !important; }
.email-body-padding { padding: 20px 16px !important; }
.email-header-padding { padding: 16px 16px !important; }
.email-footer-padding { padding: 12px 16px !important; }
.email-header-title { font-size: 16px !important; }
.info-box-padding { padding: 12px 14px !important; }
.kpi-table th, .kpi-table td { font-size: 10px !important; padding: 4px 5px !important; }
}
@media only screen and (max-width: 480px) {
.email-body-padding { padding: 16px 12px !important; }
.email-header-padding { padding: 14px 12px !important; }
.email-footer-padding { padding: 10px 12px !important; }
.email-header-title { font-size: 15px !important; }
.email-header-subtitle { font-size: 12px !important; }
.email-text { font-size: 12px !important; }
.info-box-padding { padding: 10px 12px !important; }
.kpi-table th, .kpi-table td { font-size: 9px !important; padding: 3px 4px !important; }
}
</style>
</head>
<body style="margin: 0; padding: 0; background-color: #f5f5f5; font-family: Tahoma, Geneva, sans-serif;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color: #f5f5f5; padding: 20px 0;">
<tr>
<td align="center">
<table role="presentation" class="email-container" width="680" cellpadding="0" cellspacing="0" border="0" style="background-color: #ffffff; max-width: 680px; width: 100%;">

<!-- HEADER -->
<tr>
<td class="email-header-padding" style="background-color: #2c3e50; padding: 20px 32px;">
<h1 class="email-header-title" style="margin: 0; font-family: Tahoma, Geneva, sans-serif; font-size: 18px; font-weight: bold; color: #ffffff;">{{HEADER_TITLE}}</h1>
<p class="email-header-subtitle" style="margin: 4px 0 0 0; font-family: Tahoma, Geneva, sans-serif; font-size: 13px; color: #bdc3c7;">{{HEADER_SUBTITLE}}</p>
</td>
</tr>

<!-- BODY -->
<tr>
<td class="email-body-padding" style="padding: 28px 32px;">
{{BODY_CONTENT}}
</td>
</tr>

<!-- FOOTER -->
<tr>
<td class="email-footer-padding" style="background-color: #f9f9f9; padding: 14px 32px; border-top: 1px solid #eeeeee;">
<p class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 11px; color: #888888; margin: 0; text-align: center;">This is an automated email from MC Group PCL. Please do not reply directly to this message.</p>
</td>
</tr>

</table>
</td>
</tr>
</table>
</body>
</html>
```

## Reusable Components (insert into `{{BODY_CONTENT}}`)

### Greeting
```html
<p class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 13px; color: #222222; margin: 0 0 18px 0;">Dear All,</p>
```

### Info Box (slate border)
```html
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-bottom: 20px;">
<tr>
<td class="info-box-padding" style="background-color: #f9f9f9; border-left: 3px solid #2c3e50; padding: 14px 18px;">
<p class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 13px; color: #222222; margin: 0 0 8px 0; font-weight: bold;">{{INFO_TITLE}}</p>
<ul style="margin: 0; padding: 0 0 0 20px; list-style-type: disc;">
<li class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 13px; color: #333333; margin-bottom: 4px;">{{ITEM_1}}</li>
<li class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 13px; color: #333333;">{{ITEM_2}}</li>
</ul>
</td>
</tr>
</table>
```

### Warning Box (yellow border)
```html
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-bottom: 20px;">
<tr>
<td class="info-box-padding" style="background-color: #fef9e7; border-left: 3px solid #f39c12; padding: 10px 14px;">
<p class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 13px; color: #7d6608; margin: 0;">{{WARNING_TEXT}}</p>
</td>
</tr>
</table>
```

### Success Box (green border)
```html
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-bottom: 20px;">
<tr>
<td class="info-box-padding" style="background-color: #eafaf1; border-left: 3px solid #27ae60; padding: 10px 14px;">
<p class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 13px; color: #1e8449; margin: 0;"><strong style="color: #27ae60;">{{SUCCESS_TEXT}}</strong></p>
</td>
</tr>
</table>
```

### Error Box (red border)
```html
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-bottom: 20px;">
<tr>
<td class="info-box-padding" style="background-color: #fdedec; border-left: 3px solid #e74c3c; padding: 10px 14px;">
<p class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 13px; color: #922b21; margin: 0;"><strong style="color: #e74c3c;">{{ERROR_TEXT}}</strong></p>
</td>
</tr>
</table>
```

### Section Title
```html
<p class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 13px; color: #222222; margin: 0 0 8px 0; font-weight: bold;">{{SECTION_TITLE}}</p>
```

### Body Text
```html
<p class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 13px; color: #333333; margin: 0 0 20px 0; line-height: 1.6;">{{TEXT_CONTENT}}</p>
```

### Link
```html
<a href="mailto:{{EMAIL}}" style="color: #0563C1; text-decoration: underline;">{{DISPLAY_TEXT}}</a>
```

### Table (full)
```html
<table role="presentation" class="kpi-table" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-bottom: 20px;">
<thead>
<tr style="background-color: #2c3e50;">
{{TH_CELLS}}
</tr>
</thead>
<tbody>
{{TABLE_ROWS}}
</tbody>
</table>
```

### TH Cell
```html
<th class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 11px; color: #ffffff; padding: 8px 10px; text-align: left; font-weight: bold; border-bottom: 2px solid #1a252f;">{{COL_LABEL}}</th>
```

### TR (odd row)
```html
<tr>{{TD_CELLS}}</tr>
```

### TR (even row)
```html
<tr style="background-color: #fafafa;">{{TD_CELLS}}</tr>
```

### TD Cell (normal)
```html
<td class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 11px; color: #333333; padding: 7px 10px; border-bottom: 1px solid #e0e0e0;">{{VALUE}}</td>
```

### TD Cell (green/positive)
```html
<td class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 11px; color: #27ae60; padding: 7px 10px; border-bottom: 1px solid #e0e0e0; font-weight: bold;">{{VALUE}}</td>
```

### TD Cell (red/negative)
```html
<td class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 11px; color: #e74c3c; padding: 7px 10px; border-bottom: 1px solid #e0e0e0; font-weight: bold;">{{VALUE}}</td>
```

### TD Cell (yellow/warning)
```html
<td class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 11px; color: #e67e22; padding: 7px 10px; border-bottom: 1px solid #e0e0e0; font-weight: bold;">{{VALUE}}</td>
```

### TD Cell (bold label)
```html
<td class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 11px; color: #222222; padding: 7px 10px; border-bottom: 1px solid #e0e0e0; font-weight: bold;">{{VALUE}}</td>
```

### Divider
```html
<hr style="border: none; border-top: 1px solid #e0e0e0; margin: 20px 0;" />
```

### Signature
```html
<p class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 13px; color: #222222; margin: 0;">Best Regards,</p>
<p class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 13px; color: #222222; margin: 4px 0 0 0; font-weight: bold;">{{TEAM_NAME}}</p>
```

### Help/Contact Line
```html
<p class="email-text" style="font-family: Tahoma, Geneva, sans-serif; font-size: 13px; color: #333333; margin: 0 0 20px 0; line-height: 1.6;">If you find any data errors or need additional assistance, please describe the details and send an email to <a href="mailto:it-helpdesk@mcgroupnet.com" style="color: #0563C1; text-decoration: underline;">it-helpdesk&#64;mcgroupnet.com</a></p>
```

## Sending Steps

1. Build the HTML by replacing all `{{PLACEHOLDER}}` values
2. Minify: remove all newlines (replace with spaces), collapse multiple spaces
3. Call `mcp__ms-outlook__outlook_send_mail` with `html: true`, `to`, `subject`, and the minified `body`
4. Use the user's Outlook address from `mcp__ms-outlook__outlook_whoami`
5. Set `importance: "normal"` unless urgent

## Compatibility

| Client | Renders | Notes |
|--------|---------|-------|
| Outlook Desktop (Windows) | Full support | Uses Word renderer, reads inline styles + MSO conditionals |
| OWA (browser) | Full support | Reads inline styles + `<style>` block |
| Outlook Mobile (iOS/Android) | Full support | Responsive via `@media` breakpoints |
| Gmail / Webmail | Full support | Inline styles work everywhere |
