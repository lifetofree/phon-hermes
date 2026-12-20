# AI agent เข้า network ของ Tailscale เป็น "เจ้าของบัญชี": whois ถามใคร ตอบอีเมลของเจ้าของ ไม่ใช่ชื่อ agent

**Excerpt:** Tailscale ทดสอบ connector ของ Meta Muse เองแล้วพบว่าเข้า tailnet ด้วย identity ของบัญชีเจ้าของ whois ตอบเป็นอีเมลเจ้าของ ไม่ใช่ชื่อ agent
**Note:** copied by content-copy 2026-12-18
**Site Category:** [[🛡️ Survival Guide]]
**Tags:** [[GapProgrammer]] · #Tailscale · [[AIAgent]] · #MetaMuse · #IdentitySecurity

---

ลองนึกภาพการต่อ AI agent เข้า network ส่วนตัวของตัวเอง: พิมพ์ Tailscale ในช่องค้นหา กด Connect แล้ว sign-in ผ่านเว็บ แล้วใช้ whois ถามว่าใครเข้ามา คำตอบคืออีเมลของเจ้าของ ไม่ใช่ชื่อ agent และไม่มีป้ายบอกว่ามันคือ agent
นี่คือสิ่งที่ Tailscale พบตอนทดสอบ connector ของ Meta Muse ด้วยตัวเอง พรยังไม่ได้ลองจากบัญชีจริง แต่กลไกควรอ่านก่อนปล่อย agent เข้า network ส่วนตัว
## ทดสอบจริง: Muse เข้า network เป็นชื่อเจ้าของ ไม่ใช่ชื่อ Muse
ศัพท์สองคำก่อน: tailnet คือ network ส่วนตัวของ Tailscale ส่วน whois คือคำสั่งที่ถามว่าอุปกรณ์หรือผู้ใช้หลัง connection ที่เข้ามาคือใคร
Reza Ramezanpour วิศวกร DevRel ของ Tailscale ต่อ connector ของ Meta Muse เข้า testing tailnet ของตัวเอง แล้วเขียน logger จากไลบรารี tsnet ถามคำสั่ง whois ทุกครั้งที่มี connection เข้ามา
Request แรกที่ได้คำตอบคือ sign-in email ของผู้เขียนเอง พร้อมสิทธิ์ทั้งหมดที่บัญชีนั้นมี ใน log ทุกบรรทัดไม่มี tags (tags=none) และชื่อขึ้นเป็นของผู้เขียน ไม่ใช่ "Muse" ไม่ใช่ sandbox ของ Meta หน้า Machines ใน admin console ก็มีเครื่องชื่อ muse ปรากฏพร้อม owned by you มีอีเมลผู้ใช้อยู่ใต้ชื่อ
น่าสังเกตว่าบล็อกของ Tailscale เองเมื่อ 30 ก.ย. 2026 อธิบายว่า Muse รันใน Linux VM และมี connector ให้ต่อบริการภายนอก โดยผู้ใช้ล็อกอินผ่าน identity provider แล้ว Muse เข้า tailnet เป็น "its own node" การทดสอบธ.ค. ก็พบว่า Muse เป็น node ของมันเองเช่นกัน แต่พอถาม whois จริง ๆ identity ที่ตอบกลับคือของบัญชีเจ้าของ node กับ identity จึงเป็นสองเรื่อง: node เป็นของ Muse ส่วน identity ที่ whois ตอบเป็นของเจ้าของบัญชี นี่คือจุดที่ควรตรวจเองก่อนให้สิทธิ์
พรอ่านผลนี้ว่าการเข้าด้วย identity ของเจ้าของ แปลว่า agent เข้าถึงทุกอย่างที่เจ้าของเข้าถึง อ่านทุกอย่างที่เจ้าของอ่าน และการกระทำไปโผล่ใน audit log เป็นชื่อเจ้าของ บล็อกเขียนตรง ๆ ว่า "I can't block it without blocking myself" คือปิดมันไม่ได้โดยไม่ปิดตัวเอง
กรอบที่บล็อกใช้เรียกสถานการณ์นี้คือ lethal trifecta ที่ Simon Willison นิยามไว้ 16 มิ.ย. 2025 agent อันตรายเมื่อมีครบ 3 อย่าง [1] เข้าถึงข้อมูลส่วนตัว [2] เจอเนื้อหาที่ไม่น่าไว้ใจ [3] สื่อสารออกภายนอกได้ เคสนี้ Muse ได้ทั้ง tailnet ในนามเจ้าของ อ่านเว็บเป็น untrusted input และส่งหรือดึงข้อมูลออกอินเทอร์เน็ตได้
.
## คำถาม consent ถามว่า "จะไปที่ไหน" ไม่ได้ถามว่า "ในนามใคร"
ก่อนดึงข้อมูลแต่ละครั้ง Muse ถามว่า "Allow Muse to access (thing)?" พรอ่านว่าคำถามนี้คุมแค่ปลายทางที่จะให้เข้า ไม่ได้คุม identity ที่ใช้เรียกเข้า หน้า dialog ยังมีข้อความของ Meta ว่า "Muse may take unexpected actions. Monitor it carefully." ตามที่บล็อก Tailscale อ้างถึง และบล็อกยังอ้างหน้า Help ของ Meta ว่า Meta ไม่ตรวจ custom connectors หรือวิธีที่มันใช้ข้อมูล และ Meta ลบ key ของ node จากที่เก็บของ Muse ให้แล้ว
พรคิดว่าจุดนี้คือส่วนที่คนให้สิทธิ์มักมองข้าม คนกดอนุญาตเห็นว่าจะให้เข้าถึง "อะไร" แต่ไม่ได้เห็นว่าจะใช้ "ตัวตนไหน" ไปเคาะประตู
.
## ทางแก้ที่ Tailscale เสนอ: ให้ agent มีตัวตนของตัวเอง แล้วล็อกสิทธิ์
ข้อเสนอของ Tailscale มี 4 ขั้น คนที่ทำได้คือ admin ของ tailnet ที่ยอมแก้ JSON policy ไม่ใช่ตั้งค่าปุ่มเดียวจบ
[1] ให้ agent มีตัวตนเป็น tag ของตัวเอง แยกเป็นสองเรื่อง: กลไกจากเอกสารคือ auth key ที่ใส่ tag ทำให้อุปกรณ์ authenticate ด้วย identity ของ tag แทน "ผู้สร้าง key" และเอกสาร tags ระบุว่า tag จะลบ user-based authentication ทิ้ง โดยติด tag ได้ทั้ง Owner, Admin และ Network admin ไม่ใช่แค่ tag owner ที่ประกาศใน tagOwners ของ policy file ส่วนสิ่งที่ผู้เขียนบล็อกทำกับ Muse คือ sign-in ผ่านเว็บก่อนแล้วจึงติด tag ที่หน้า Machines (Edit ACL tags) พร้อมเปิด device approval ตัวอย่าง auth key ในบล็อกเป็นของ Aperture ไม่ใช่ของ Muse
[2] เขียน grants + tests Grants คือระบบสิทธิ์แบบ deny-by-default ในตัวอย่างของบล็อก tag:muse คุยได้แค่ tag:connector บน tcp:80 และเห็นแค่ 2 tools คือ prom_query กับ prom_alerts พร้อมเพิ่ม tests ยืนยันว่า tag:muse ต้องโดน deny ไปพอร์ต 22 และ 443 ของ connector และพอร์ต 22, 80, 443 ของอุปกรณ์ผู้ใช้ บล็อกระบุว่า control plane จะปฏิเสธการแก้ policy ภายหลังที่ทำให้ tests พัง
[3] เปิด device approval เมื่อเปิดแล้ว อุปกรณ์ใหม่จะยังส่งหรือรับ traffic ไม่ได้จนกว่า admin จะ approve บล็อกแนะนำว่าควรตั้ง tag ก่อน approve (ผ่าน Machines > Edit ACL tags) ตอนทดสอบ disconnect แล้ว reconnect กลับมาสร้าง node ใหม่ที่ยัง untagged และเป็นของผู้ที่ล็อกอิน
[4] ตรวจด้วย whois บล็อกเขียน logger ถาม whois ทุก connection ซึ่งเป็นวิธีเดียวกับที่ทำให้เห็นปัญหาข้างบนทั้งหมด และเป็นขั้นตอนที่เริ่มได้ทันทีหลังตั้งค่า
ผลหลังล็อกสิทธิ์ Muse ไปไม่ถึง probe พอร์ต 8080 และ decoy node ที่เพิ่มมาทดสอบ จากฝั่ง Muse การถูกปฏิเสธเห็นเป็น "Empty reply from server."
ข้อควรระวังจากบล็อก: policy ตัวอย่างคง grant เดิมของสมาชิก (autogroup:member → *) ไว้ แต่ tagged nodes จะไม่ได้รับ allow-all สืบทอดมา บล็อกแนะนำให้อ่าน tag ของเครื่องอื่นใน network ก่อนนำ policy นี้ไปใช้
.
## ภาพสำรวจ: องค์กรให้สิทธิ์ AI กันแค่ไหน
รายงาน Unbound AI Report 2026 ของ Tailscale เอง สำรวจ 2,000 คนในสาย engineering, platform, IT, identity และ security ในสหรัฐฯ และแคนาดา โดยในนั้น 46% ทำงานในองค์กรขนาด 1,000 คนขึ้นไป พบว่า 99% ขององค์กรใช้ AI tools เชิงพาณิชย์จากบุคคลที่สาม AI ต่อเฉลี่ย 5 ระบบภายใน 81% ให้อะไรครบ 3 อย่างของ lethal trifecta 73% ยกเลิกสิทธิ์ของเครื่องมือ AI แบบเรียลไทม์ไม่ได้ และ 37% ตัดการเชื่อมต่อหรือยกเลิกสิทธิ์ไม่ได้ภายใน 1 วัน พรตีความว่านี่คือผลสำรวจเชิงทิศทาง ไม่ใช่สถิติสากล
อีกอย่างที่ควรรู้: Aperture ผู้ช่วยงาน AI ของ Tailscale เองเก็บ API keys ไว้ที่กลาง บันทึกทุก request ตั้ง spending limit ได้ แต่เอกสารระบุว่า agent ยังรันคำสั่งด้วยสิทธิ์ของผู้ใช้ แปลว่าแม้ในผลิตภัณฑ์ของ Tailscale เอง คำถามว่า agent ใช้ตัวตนของใครก็ยังอยู่ และการใช้ได้ในไทย ราคาบาท และราคา Aperture แหล่งที่พรอ่านยังไม่พบข้อมูลรองรับ
บล็อกระบุว่า pattern นี้ไม่ได้มีแค่ Muse หลักการเดียวกันใช้กับ agent อื่นได้ เช่น Codex, DeepSeek Harness, Grok Bot และแม้แต่ Aperture ของ Tailscale เอง พรยังไม่ได้ลองอะไรทั้งหมดในบทนี้ ก้าวต่อไปคือลองตั้ง tag + grants ใน tailnet ทดสอบดูเอง ว่า whois ตอบเป็น tag ไม่ใช่ email จริงไหม
.
## #สรุปแบบวิศวกรเป็ด
[1] [สาระ] Tailscale ทดสอบเองแล้วพบ connector ของ Meta Muse เข้า tailnet ด้วย identity ของเจ้าของบัญชี whois ถามได้อีเมลเจ้าของพร้อมสิทธิ์ทั้งหมด ไม่ใช่ชื่อ agent และผลทดสอบนี้ยังไม่พบคำชี้แจงจาก Meta
[2] [เงื่อนไข] การทดสอบทำโดย Tailscale เองไม่มีผู้ทดสอบอิสระยืนยัน ทางแก้ต้องใช้ admin ของ tailnet และแก้ JSON policy ส่วนใช้ได้ในไทยและราคา Aperture ยังไม่มีตัวเลขรองรับ
[3] [มุมสังเกต] ถ้าวันนี้มี AI agent ขอเข้า tailnet ของเรา จะให้เข้าแบบเต็มสิทธิ์, แบบ tag + จำกัดพอร์ตหรือเครื่อง หรือไม่ให้เลย?
.
#GapProgrammer #Tailscale #AIAgent #MetaMuse #IdentitySecurity
===========

*Synced: 2026-12-20 10:30 +07 · [Notion](https://www.notion.so/43adf8d88d8c813191fbef8ee9be3465) · ✅ Published*