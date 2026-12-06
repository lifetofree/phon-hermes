# Google ไม่ได้ห้าม REST แต่ agent จะถูกบีบโควตา 1 ก.พ.

**Excerpt:** Google ไม่ได้ห้าม REST แต่ agent จะถูกบีบโควตา 1 ก.พ. 2027 แยกชัดสิ่งที่ยืนยันได้จากประโยคต้นทางของ Google (Addendum §1, quota-usage-tiers, gwscli) ออกจากสิ่งที่ยังรอคำตอบ พร้อมเช็กลิสต์ 6 ขั้นกางแผนผังระบบก่อนเส้นตาย
**Laws:** [[🛠️ Decision Protocol]] · [[🛡️ Law 3: Protect System]] · [[⚙️ Law 1: System > Emotion]]
**Site Category:** [[🎬 System in Action]]
**Tags:** [[Adduckivity]] · [[DuckOS]] · [[NeuroDivergent]] · [[ProductivityHacks]] · [[SystemInAction]] · [[AIAgents]] · #GoogleWorkspace · [[MCP]]

---

ถ้า agent ของคุณต่อ Gmail, Calendar หรือ Drive อยู่ ช่วงนี้มีข่าวว่า Google จะเปลี่ยนวิธีที่ agent เข้าถึง Workspace
พรเลยไปไล่อ่านเอกสารของ Google เองดู แล้วแยกเป็นสองกอง คือที่ยืนยันได้ กับที่ยังยืนยันไม่ได้
.
## ที่ยืนยันได้จากเอกสารนักพัฒนาของ Google
[1] MCP server ของ Workspace เปิด public developer preview ตั้งแต่เดือนพฤษภาคม 2026
[2] ระดับมาตรฐานได้ MCP request ฟรี 5,000 ครั้งต่อวัน ต่อโปรเจกต์ ต่อผลิตภัณฑ์ (Gmail, Calendar, Drive นับแยกกัน)
[3] วันที่ 1 เมษายน 2027 โปรเจกต์ที่ไม่ได้ลงทะเบียนจะกลับไปใช้ลิมิตระดับมาตรฐาน
[4] Gmail, Calendar และ Drive MCP ใน Scaled Tier ไม่มีโควตาฟรีและคิดเงินตั้งแต่ request แรก เริ่ม 1 เมษายน 2027 (ยืนยันแล้วทั้งสามตัว)
[5] โควตา REST API ยังอยู่ และมีข้อยกเว้นสำหรับการใช้ภายในองค์กร
.
## ที่พรยังยืนยันไม่ได้
[1] GA จริง = 24 พฤศจิกายน 2026 ตามบล็อก Workspace Updates ของ Google เอง (workspaceupdates. googleblog. com/ 2026/ 11/ mcp-servers-cli-standardized-usage-tiers-now-available. html)
[2] Workspace AI Tools Addendum (workspace. google. com/ terms/ ai-tools/) Section 1 กำหนดให้ GWS Access Tool ที่เป็นหรือถูกขับโดย AI Agent ต้องใช้ Google MCP
[3] 1 ก.พ. 2027 บังคับใช้ทางเทคนิค (developers. google. com/ workspace/ guides/ quota-usage-tiers): agent ที่ยิง REST ตรงจะถูกจำกัดโควตา Standard Tier ไม่ว่าเลือก tier ไหน
[4] gwscli = CLI ทางการของ Google (developers. google. com/ workspace/ guides/ workspace-cli) ส่วน gws บน GitHub = โปรเจกต์ชุมชน ที่ Google แนะนำให้ย้ายมา gwscli
ที่ยังค้างเป็นคำถามจริง ๆ มีสองช่อง: (ก) ความครอบคลุมของ Addendum ที่พูดถึง tool ที่ถูกขับโดย AI Agent ไม่จำกัดแค่ REST · agent ที่อ่าน Gmail ผ่าน IMAP หรือ Python เข้าข่ายหรือไม่ ยังไม่ได้ถามทาง Google (ข) Composio เรียก Gmail API ให้บอทผ่าน REST ข้างหลังหรือเปล่า พรจะถามทาง Composio แล้วจะอัปเดตตรงนี้
ผลการเช็ก (30 พ.ย. 2026): ข้อ [2] และ [3] เจอประโยคต้นทางแล้ว · Workspace AI Tools Addendum (workspace. google. com/ terms/ ai-tools/) Section 1: "The GWS Access Tool must use a Google MCP where the GWS Access Tool is or is driven by an AI Agent, an AI Harness or an AI model or service employing an AI model." และหน้า developers. google. com/ workspace/ guides/ quota-usage-tiers ระบุ "MCP requirement enforcement | February 1, 2027"
· แปลคร่าว ๆ: เครื่องมือที่ต่อข้อมูล Workspace ถ้าเป็นหรือถูกขับโดย AI agent ต้องใช้ Google MCP ในฐานะช่องทางการเชื่อมต่อ (Addendum ใช้กับใครบ้างในเชิงปฏิบัติ ยังไม่ชัดในหน้านั้น จะถามเพิ่ม)
หมายเหตุความแม่น: กลไกจริงไม่ใช่ "ห้าม" · นับ 1 ก.พ. 2027 agent ที่ยิง REST ตรงจะถูกจำกัดโควตา Standard Tier เท่านั้นไม่ว่าจะเลือก tier ไหน
ข้อ [1] วัน GA จริง = 24 พฤศจิกายน 2026 ตามบล็อก Workspace Updates ของ Google เอง ไม่ใช่ 25 ตามเว็บรวมข่าว
ข้อ [4] gwscli เป็นชื่อ CLI ทางการจริง (developers. google. com/ workspace/ guides/ workspace-cli) ส่วน gws บน GitHub เป็นโปรเจกต์ชุมชน คนละตัวกัน
· ประโยคต้นทางของข้อกำหนดถูกยกมาแล้วด้านบน (Addendum §1 + หน้า quota-usage-tiers)
· วันนี้ทุกข้ออ้างหลักมีประโยคต้นทางแล้ว ยกเว้นคำถาม IMAP/Python กับ Composio ที่รอคำตอบจาก Google และ Composio
.
### หมายเหตุเรื่องชื่อ "GWS MCP"
มีอย่างน้อยสองอย่างที่คนเรียกใกล้กัน อย่างแรกคือ MCP server ที่ Google โฮสต์เอง อย่างที่สองคือ gws ที่ชุมชนทำ สองอย่างนี้คนละเรื่อง ถ้าคุณใช้ของชุมชน เรื่อง "ต้องย้ายตามกำหนดของ Google" อาจไม่เกี่ยวกับคุณเลย บทความนี้พูดถึงของที่ Google โฮสต์เป็นหลัก
.
### เคสของพร
เคสของพร (ข้อมูล ณ 30 พ.ย. 2026): ยังไม่ได้ต่อ Google-hosted MCP และยังไม่ได้ติดตั้ง gwscli บนเครื่องที่รัน agent · งาน Gmail และปฏิทินของทีมยังวิ่งผ่านช่องทางเดิม (IMAP/Python) ที่ไม่ผ่าน MCP ของ Google ส่วน Composio ที่เล่าไว้ในชิ้นก่อนคือตัวกลางภายนอกให้บอทต่อเครื่องมือ ซึ่งเป็นคนละเส้นทางกับ MCP ที่ Google โฮสต์เอง แปลว่ากำหนดใหม่นี้ยังไม่ยุ่งกับงานที่วิ่งอยู่ตอนนี้ แต่ทีมวางแผนจะลอง gwscli ในโปรเจกต์ทดสอบเล็กที่สุดก่อนเส้นตาย ตามเช็กลิสต์ด้านล่าง
.
## เช็กลิสต์ก่อน 1 กุมภาพันธ์ 2027 (วันบีบโควตา agent) · 1 เมษายน = วันเริ่มคิดเงินและบังคับโควตาทั่วไป
[1] ทำรายการว่า agent แต่ละตัวต่ออะไรใน Workspace ผ่านทางไหน (REST, MCP หรืออย่างอื่น)
[2] แบ่งเป็นสามกลุ่ม อ่านอย่างเดียว เขียนได้ และต้องผ่านการอนุมัติจากคน
[3] เริ่มย้ายจากงานอ่านอย่างเดียวก่อน เพราะพังแล้วไม่มีอะไรเสียหาย
[4] ทดลองในโปรเจกต์เล็กที่สุด แล้วนับว่าใช้ MCP request ต่อวันเท่าไร เทียบกับเพดาน 5,000
[5] ทดสอบกรณีโทเคนหมดอายุกับงานที่ถูกยกเลิกกลางคัน
[6] ซ้อมแบบ dry-run ก่อนเปิดจริง
ตอนนี้ยังไม่ใช่เวลาตื่นตระหนก แต่เป็นเวลาหยิบแผนผังระบบออกมากางบนโต๊ะ
## #สรุปแบบวิศวกรเป็ด
[สาระ] Google กำลังเปลี่ยนกติกาโควตาและราคาของ Workspace MCP สิ่งที่ยืนยันได้คือเพดาน 5,000 request ต่อวันและวันที่ 1 เมษายน 2027
[เงื่อนไข] ข้อบังคับ MCP กับวันบีบโควตา 1 กุมภาพันธ์ 2027 มีประโยคต้นทางยืนยันแล้ว แต่การบังคับใช้จริงคือการบีบโควตา ไม่ใช่สั่งห้าม ทีมที่โควตา Standard พออยู่แล้วจึงยังเดินหน้าได้ช้า ๆ ไม่ต้องตกใจ
[มุมสังเกต] ข่าวที่มีวันที่ชัดมักเป็นข่าวที่ถูกส่งต่อมาหลายทอด ก่อนวางแผนให้หาหน้าที่ต้นทางเขียนเองก่อน
.
#Adduckivity #DuckOS #NeuroDivergent #ProductivityHacks #SystemInAction #AIAgents #GoogleWorkspace #MCP
===========

*Synced: 2026-12-06 10:31 +07 · [Notion](https://www.notion.so/428df8d88d8c80199ef8c80f512e90b3) · ✅ Published*