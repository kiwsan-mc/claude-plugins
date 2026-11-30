# MCG Company Knowledge Agent

Claude Code / Claude Desktop plugin for answering questions from MC Group company
documents and internal announcements (HR, policies, handbooks, All Staff 2026)
through the **CompanyKnowledge MCP server**.

> Plugin นี้เป็น “สมอง/กฎการตอบ” — ต้องมี CompanyKnowledge MCP server
> ติดตั้งใน Claude Desktop ก่อน จึงจะอ่านไฟล์ได้

## Prerequisite — CompanyKnowledge MCP server

Server อยู่ที่ repo `ai-gateway`:

```
D:\GitHub\ai-gateway\container-apps\company-knowledge-mcp\
```

ทำตาม `README.md` ของ server:

```powershell
cd D:\GitHub\ai-gateway\container-apps\company-knowledge-mcp
uv sync
```

แล้วเพิ่มใน `%APPDATA%\Claude\claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "CompanyKnowlage": {
      "command": "D:\\GitHub\\ai-gateway\\container-apps\\company-knowledge-mcp\\.venv\\Scripts\\python.exe",
      "args": [
        "D:\\GitHub\\ai-gateway\\container-apps\\company-knowledge-mcp\\server.py"
      ],
      "env": {
        "COMPANY_DOCS_ROOT": "D:\\GitHub\\ai-gateway\\container-apps\\mcp-toolbox\\docs"
      }
    }
  }
}
```

Restart Claude Desktop หลังแก้ config

### Corpus

ณ 2026-11-30 server มี:

- `all-staff/2026/` — ประกาศถึง All Staff (`staff@mcgroupnet.com`) ปี 2026
  **141 ฉบับ** + PDF แนบ **75 ไฟล์**
  - `INDEX.md` = สารบัญ (วันที่ / หมวด / หัวข้อ / path)
  - หมวด: policy, it, hr, company, event, other
- `hr-01.pdf` — ประกาศวันหยุดประจำปี พ.ศ. 2570 (PDF สแกน)
- ไม่รวมประกาศวันเกิด/ไว้อาลัย/พนักงานใหม่/รายชื่อผู้รับทุน (ข้อมูลส่วนบุคคล)

## Remote MCP (Azure VM)

ถ้า deploy server บน VM แล้ว expose ผ่าน auth proxy เดิม:

```
https://ca-toolbox-mcg-ai-prd.ambitiousplant-e78bb66f.southeastasia.azurecontainerapps.io/mcp/company_knowledge
```

Header (ใช้ key เดียวกับ MCP toolsets อื่น):

```
Authorization: Bearer <MCP_TOOLBOX_API_KEY>
```

หรือ `X-API-KEY: <MCP_TOOLBOX_API_KEY>` — ดู `container-apps/company-knowledge-mcp/DEPLOY.md`
ใน repo `ai-gateway`

## Install plugin

ติดตั้งผ่าน marketplace ของ repo นี้ (เหมือน plugin MCG อื่น) หรือคัดลอกโฟลเดอร์
`mcg-company-knowledge-agent` ไปไว้ใน plugins directory ของ Claude

## Skills

| Skill | หน้าที่ |
|---|---|
| `company-knowledge` | ค้น/อ่าน/สรุปเอกสารบริษัท พร้อม citation และ guardrails สำหรับข้อมูล HR |

## Tools ที่ใช้

- `server_info`
- `list_documents`
- `search_documents`
- `get_document`
- `get_page_image` (PDF ที่สแกน)
- `refresh_index`

## ตัวอย่างคำถาม

- `มีเอกสาร HR อะไรบ้าง`
- `ค้นหาเรื่องวันลาพักผ่อน`
- `ลาคลอดได้กี่วัน ต้องใช้อะไรบ้าง`
- `สวัสดิการพนักงานมีอะไรบ้าง`
- `ระเบียบการทำงานจากบ้านเขียนไว้ว่าอย่างไร`
- `สรุปเอกสาร HR หน้า 1 ให้ฟังหน่อย`
- `เปิดเอกสาร handbook หน้า 3 แล้วสรุป`

## ข้อจำกัด

- Server เป็น **read-only**
- PDF ที่สแกนเป็นภาพจะไม่มี text layer → ใช้ `get_page_image` ให้ Claude อ่านจากภาพ
- ยังไม่มี OCR ในตัว; ถ้าต้องการค้นข้อความใน scanned PDF ต้องเพิ่ม Tesseract ภายหลัง
- เอกสาร HR เป็นข้อมูลอ่อนไหว: ห้าม commit ไฟล์ใน `mcp-toolbox/docs/` และควรจำกัด
  การเข้าถึงเฉพาะผู้ที่เกี่ยวข้อง
- คำตอบไม่ใช่คำแนะนำทางกฎหมาย/แรงงาน — กรณีเฉพาะบุคคลให้ยืนยันกับฝ่าย HR

## Version

- **v1.0.0** — เริ่มต้น: skill สำหรับ CompanyKnowledge MCP (HR/policy/handbook)
