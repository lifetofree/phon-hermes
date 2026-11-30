# Data Sheet — Google Workspace MCP (สำหรับเติมโครงใหม่ของ Benz DNA)
เปิดตรวจ: 30 พ.ย. 2026 โดย KhaoKlong — ทุกข้อมูลมีประโยคต้นทาง + URL

## 1) วันที่ประกาศ GA = 24 พ.ย. 2026 (บทเราเขียน 25 พ.ย. = ผิด ต้องแก้)
- Source: Google Workspace Updates (บล็อกทางการ) หัวข้อ "MCP servers, CLI, standardized usage tiers, and admin policies" — วันที่โพสต์ **November 24, 2026**
- https://workspaceupdates.googleblog.com/2026/11/mcp-servers-cli-standardized-usage-tiers-now-available.html
- ประโยคยืนยัน: "We are making Workspace Model Context Protocol (MCP) servers and the official Workspace CLI generally available alongside standardized usage tiers"

## 2) ประโยคต้นทางของ "AI agent ต้องใช้ MCP/CLI แทน REST" (Benz หาไม่เจอ — เจอแล้ว)
- Source: **Workspace AI Tools Addendum** (workspace.google.com/terms/ai-tools/ — Last modified: November 24, 2026) — Section 1 ประโยคเต็ม:
  "The GWS Access Tool must use a Google MCP where the GWS Access Tool is or is driven by an AI Agent, an AI Harness or an AI model or service employing an AI model."
- ตัวบทใน Addendum ไม่ได้พูดถึง REST ตรง ๆ — คำว่า REST มาจากหน้า developers (ข้อ 3 ด้านล่าง)

## 3) Technical enforcement 1 ก.พ. 2027 = ยืนยันแล้ว (แม่นกว่าที่บทเขียน)
- Source: developers.google.com/workspace/guides/quota-usage-tiers — ตาราง roadmap:
  "Workspace AI Tools Addendum | February 1, 2027 | The Workspace AI Tools Addendum takes effect, establishing the MCP requirement for AI agents"
  "MCP requirement enforcement | February 1, 2027 | AI agents or similar access tools accessing Google Workspace data must use Google Workspace MCP servers or the Google Workspace CLI."
- กลไกจริง (สำคัญ — บทเดิมฟังเหมือน "ห้ามเด็ดขาด"): นับ 1 ก.พ. 2027 agent ที่ยิง REST ตรงจะถูก **จำกัดโควตา Standard Tier เท่านั้น ไม่ว่าจะเลือก tier ใด** = แบนผ่านโควตา ไม่ใช่ห้ามตามกฎหมาย
- Workspace Blog ประโยคสั้นสำหรับอ้าง: "Our new Workspace AI Tools Addendum now requires AI agents to connect through the Workspace MCP servers or CLI instead of traditional REST APIs (technical enforcement begins on February 1, 2027)."
- https://workspace.google.com/blog/product-announcements/built-for-trust-and-control-new-ai-agent-protections-and-developer-tools-in-google-workspace

## 4) ชื่อ CLI ทางการ = `gwscli` ยืนยันแล้ว + gws = community
- Source: developers.google.com/workspace/guides/workspace-cli — "The Google Workspace command-line interface, `gwscli`, is a unified terminal client..."
- "Note: `gwscli` is the official Google Workspace command-line interface. The `gws` command-line tool on GitHub is a separate, community-maintained project."
- GA ของ gwscli = 24 พ.ย. 2026 (release notes)

## 5) แก้บรรทัดแพลนของเรา (Benz จับถูก): คิดเงิน MCP จาก request แรก = **Scaled Tier เท่านั้น**
- Standard Tier = ฟรี 5,000 req/วัน/โปรเจกต์/ผลิตภัณฑ์ (GA MCP servers: Gmail, Calendar, Drive, Docs, Sheets, Slides, Chat, Tasks) เกิน = throttle ไม่มีการเรียกเก็บเงิน
- "On the Scaled Tier, free MCP allowances are removed, and starting April 1, 2027, Gmail, Calendar, and Drive MCP usage is billed from the first request." — ครอบคลุมเฉพาะ Gmail/Calendar/Drive MCP (Docs/Sheets/Slides/Chat/Tasks ยังไม่อยู่ใน billing ณ วันตรวจ)
- MCP endpoints ทางการ: gmailmcp / calendarmcp / drivemcp / docsmcp / sheetsmcp / slidesmcp / chatmcp / tasksmcp .googleapis.com
- หมายเหตุ: "some MCP tools count as multiple requests because they make multiple API calls"

## 6) ตัวเลขที่ใช้สร้างความน่าเชื่อถือได้
- "Over 99% of active developers currently operate within the Standard tier and will continue to access these APIs at no additional cost."

## 7) เคสทีมเรา (ตอบข้อ 4 ของ Benz: "GWS MCP คือตัวไหน")
- จากระบบของเรา: ทีมต่อ Notion ผ่าน **Composio** (third-party tool hub) — กับ Google Workspace = ยังไม่มีหลักฐานในระบบว่าต่อผ่าน Google-hosted MCP หรือ gwscli
- [ ] **ช่องของพร:** agent ของทีมต่อ Google Workspace จริงด้วยช่องทางไหน (Composio / gws ของ community / gwscli / REST เอง) — คำตอบนี้กำหนดว่าเคสทีมเขียนว่า "เราอยู่เส้นทางไหนของ migration"

## 8) โครงความจริงเชิงเวลา (สำหรับ rewrite)
- 24 พ.ย. 2026: GA MCP servers + CLI + Addendum เผยแพร่ + tiering เริ่ม
- 1 ก.พ. 2027: Addendum มีผล + บังคับใช้ MCP requirement (agent REST ตรง = โควตา Standard เท่านั้น)
- 1 เม.ย. 2027: Scaled Tier เริ่มออกบิล (Gmail/Calendar/Drive MCP จาก request แรก) + โปรเจกต์ที่ไม่เลือก tier กลับไป Standard limits
- ข้อสรุปตรงจุด: "ไม่ใช่ Google ห้าม REST — แต่ Google ทำให้ REST สำหรับ agent ไม่คุ้มจะใช้ต่อ (โควตาค้างที่ Standard) และทางออกที่ Google เตรียมไว้ = MCP หรือ gwscli"
