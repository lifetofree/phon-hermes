<!-- Archived from https://gap-programmer.com/perplexity-for-engineering/ on 2026-12-19 by sync_wp_posts.py -->
Title: Perplexity เปิดตัว AI เขียนโค้ดสลับโมเดลกลางงานได้: สั่ง Gemini เขียน ให้ Claude ตรวจ ปิดฝาแล็ปท็อปงานยังเดินต่อ
Date: 2026-12-19T13:14:02
Link: https://gap-programmer.com/perplexity-for-engineering/
-->

Perplexity เปิดตัว AI เขียนโค้ดสลับโมเดลกลางงานได้: สั่ง Gemini เขียน ให้ Claude ตรวจ ปิดฝาแล็ปท็อปงานยังเดินต่อ

ถ้าสลับโมเดลแล้วบริบทหาย ปิดฝาแล็ปท็อปแล้วงานหยุด และอยากได้คำตอบก่อนจ่ายเงิน Perplexity for Engineering (เปิดตัว 17 ธ.ค. 2026) อ้างว่าตอบทั้งสามข้อได้ แต่พรเปิดเอกสารทางการและตารางอันดับตรวจทีละข้อแล้วพบคำที่ยังติดเงื่อนไข

Perplexity for Engineering คือชุดเครื่องมือเขียนโค้ดบน Perplexity Computer ตัว agent รันบนคลาวด์ของ Perplexity ส่วนเครื่องมือที่แตะโค้ดจริง รันคำสั่ง แก้ไฟล์ และรันเทสต์ อยู่บนเครื่องที่เราเลือก Help Center ระบุสามทาง คือ This Mac, connected device (เครื่อง Mac หรือ Linux อื่น เช่น devbox หรือ GPU server) หรือคลาวด์

Connected Devices ช่วยเชื่อม laptop, workstation หรือเครื่อง Linux เข้ากับแอป Mac และ CLI และ import การตั้งค่า SSH เดิมได้

พรมองว่าการแยกสองชั้นนี้คือจุดที่คนระวังเรื่องโค้ดออกนอกเครื่องจะสนใจ เครื่องมือรันบนเครื่องเราได้ แต่แหล่งอ้างอิงยังไม่ได้ระบุว่ารหัสหรือบริบทของโค้ดถูกส่งขึ้นคลาวด์หรือไม่

บล็อกของ Perplexity อธิบายว่าเลือกโมเดลแยกกันต่อ task ได้ และสลับไปโมเดลจากผู้ให้บริการอื่นระหว่างสองข้อความใน task เดียวกันได้ โดย task และประวัติยังอยู่ ใช้สองโมเดลเป็นคู่กันได้ ตัวหนึ่งเขียน อีกตัวรีวิวงาน

โมเดลที่รองรับตามบล็อกของ Perplexity คือ frontier models จาก Anthropic, OpenAI, Google และผู้ให้บริการ frontier ระดับเดียวกัน ส่วน The Decoder ระบุว่ารองรับ xAI และ open-weight models (โมเดลที่เปิดน้ำหนักให้โหลดใช้เอง) ด้วย ในกรอบงานเดียวชื่อ Code Mode บล็อกระบุว่าบริบทที่ agent ต้องใช้ (บทสนทนาย้อนหลัง ความรู้เรื่องโค้ดเบส การตัดสินใจสำคัญของผลิตภัณฑ์) อยู่ใน harness (กรอบโปรแกรมที่รับส่งงานให้โมเดล) ไม่ผูกติดกับโมเดลตัวใดตัวหนึ่ง

The Register อ้างโพสต์ของซีอีโอ Aravind Srinivas ว่า Computer เปิดตัวครั้งแรกในรูป cloud agent ใน sandbox การยอมรับเร็ว ยกเว้นนักพัฒนาจริง รวมถึงวิศวกรของ Perplexity เอง อุปสรรคหลักตามโพสต์คือความไม่ตรงกันระหว่าง cloud sandbox กับ dev environment ที่มี credential และรันบนเครื่อง local หรือเครื่อง dev ของบริษัท

The Register ระบุว่า Perplexity ไม่เปิดเผยกลไกการเลือกโมเดลอัตโนมัติ (model routing) และลูกค้า override การเลือกอัตโนมัติได้เอง

พรมองว่าข้อนี้คือจุดขายที่จับต้องได้ที่สุดของบทนี้ ไม่ใช่ตัวเลขอันดับ แต่คือประวัติงานที่ไม่หายตามโมเดล

ตาราง Artificial Analysis Coding Agent Index ที่พรเช็กสด 19 ธ.ค. 2026: Perplexity CLI 60.22 คะแนน อันดับ 1, GitHub Copilot (Copilot Fusion, max) 60.14 คะแนน อันดับ 2 ห่างกัน 0.08 คะแนน

แถวอันดับ 1 คือการผสม 2 โมเดล: Gemini 4 Carbon (high) เขียนโค้ด และ Claude Opus 5.5 critic (max) ตรวจงาน ไม่ใช่โมเดลเดียวเหมือนหลายแถวของคู่แข่ง ค่า index มาจากค่าเฉลี่ยถ่วงน้ำหนักเท่ากันของ 3 ชุดทดสอบรวม 322 งาน คือ FrontierCode-AA 2.0 (46.32, 132 งาน), SWE-Atlas-QnA-AA (66.67, 124 งาน) และ Terminal-Bench 4.1 (67.68, 66 งาน)

ต้นทุนที่ Artificial Analysis วัดได้คือ $10.92 ต่องาน เทียบ Copilot Fusion ที่ $4.13 แพงกว่าราว 2.6 เท่า และเวลาเฉลี่ยต่องานราว 59 นาที เทียบ 30 นาที แถวข้างเคียงบน index มี Claude Code (Opus 5.5, Max) 58.16 / $12.61, Claude Code (Fable 5.2, High) 58.24 / $7.51 และ Codex (GPT-6.3 Astra, Xhigh) 53.62 / $3.35

ฝั่งบริษัท Perplexity รายงานว่ารัน Terminal-Bench 4.1 (66 งาน) เอง โดย pass rate ต่างจาก native harness ไม่เกิน 2 percentage points ต้นทุนเท่ากับ Antigravity และต้นทุน API ต่ำกว่า Codex 21% ต่ำกว่า Claude Code 28% ทั้งหมดเป็นตัวเลขของ Perplexity เอง ยังไม่มีผลทดสอบอิสระยืนยัน

The Register ระบุว่า เวลายื่นข่าว (18 ธ.ค. 2026 เวลา 21:24 UTC) index ยังไม่รวมแถว Perplexity CLI การเช็กสดของพร 19 ธ.ค. พบแถวแล้ว

พรมองว่าอันดับ 1 ที่ห่าง 0.08 คะแนนพร้อมต้นทุน 2.6 เท่าควรอ่านคู่กัน คะแนนบอกว่างานจบ แต่ต้นทุนกับเวลาคือสิ่งที่ต้องจ่ายทุกเดือน

เงื่อนไขของคำว่าปิดฝาแล็ปท็อปงานยังต่อ: Help Center ระบุว่า session อยู่ในคลาวด์ งานจึงเดินต่อหลังปิดฝาได้เมื่อรันบนคลาวด์หรือเครื่องที่เปิดทิ้งไว้ และระบุตรงว่า “Switching devices during a session doesn’t copy files or running processes between machines” (การสลับเครื่องระหว่าง session ไม่คัดลอกไฟล์หรือ process ที่กำลังรันไปเครื่องใหม่)

Perplexity Teammates คือ persistent agent (agent ที่รันค้างไว้ได้) สำหรับงานระยะยาว เชื่อมต่อ Slack, GitHub และ Linear ได้ Perplexity อธิบายว่า Teammates เฝ้าดูเครื่องมือที่เชื่อมไว้แล้วเริ่มงานเมื่อมีอะไรเข้ามา ยังเป็นคำอธิบายจากบริษัท ไม่มีผลทดสอบอิสระยืนยัน

ข้อจำกัด: Teammates ยังเป็น research preview เปิดเฉพาะแผน individual Max, Enterprise Pro และ Enterprise Max คนอยู่แผน Free หรือ Pro ต้องอัปเกรดเป็น Max ก่อน ส่วน Perplexity for Engineering ใช้ได้ในแผน Pro, Max และ Enterprise ที่มี Computer

ราคา (พรเช็ก 19 ธ.ค. 2026 ตัวเลขอาจเปลี่ยน): Pro $17 ต่อเดือนเมื่อจ่ายรายปี และ Max $167 ต่อเดือนเมื่อจ่ายรายปี (The Register ยืนยันตัวเลขรายปี) ส่วน Enterprise Pro $40 ต่อที่นั่งต่อเดือน หรือ $400 ต่อปี และ Enterprise Max $325 ต่อที่นั่งต่อเดือน หรือ $3,250 ต่อปี (Help Center Enterprise FAQ) ระบบ credits: 100 credits = $1 · งาน Engineering นับโควตารวมกับ Computer เดิม แผน Max ได้ 10,000 credits ต่อเดือน พร้อมโบนัส 35,000 credits ให้ครั้งเดียว (หมดอายุในราว 30 วัน)

เริ่มงานได้จากแอป Mac หรือ CLI บน macOS/Linux เท่านั้น ยังไม่มีหลักฐานรองรับ Windows ส่วนเว็บ iOS และ Android ใช้ติดตามงานและสั่งงานเพิ่มได้ การ import จากเครื่องมืออื่น (Claude, ChatGPT/Codex, Grok Build เดิมชื่อ Cursor, Antigravity/Gemini CLI) นำเข้าได้เฉพาะ projects, Skills, connectors และ remote devices ส่วนประวัติแชทเอกสาร Help Center สองหน้าอธิบายไม่ตรงกัน (Import Setup บอกว่าไม่นำเข้า ส่วน What is บอกว่านำเข้าได้) พรยังไม่ได้ทดสอบ

พรมองว่าเงื่อนไขปิดฝาแล็ปท็อปกับข้อจำกัดของ Teammates คือสองจุดที่ควรอ่านก่อนจ่ายเงิน ไม่ใช่หลังจ่ายแล้วเจอ

[1] [สาระ] Perplexity เปิดตัว Perplexity for Engineering 17 ธ.ค. 2026 เอเจนต์เขียนโค้ดที่สลับโมเดลกลางงานได้ (Gemini 4 Carbon เขียน Claude Opus 5.5 ตรวจ) agent อยู่บนคลาวด์ เครื่องมือรันบนเครื่องเรา และขึ้นอันดับ 1 ของ Artificial Analysis Coding Agent Index ที่ 60.22 คะแนน ห่างอันดับ 2 (Copilot Fusion 60.14) แค่ 0.08

[2] [เงื่อนไข] แถวอันดับ 1 คือ config 2 โมเดลผสม ต้นทุนที่ Artificial Analysis วัดได้ $10.92 ต่องาน แพงกว่า Copilot Fusion ($4.13) ราว 2.6 เท่า ส่วนคำว่าปิดฝาแล็ปท็อปงานยังต่อ ต้องรันบนคลาวด์หรือเครื่องที่เปิดทิ้งไว้ Teammates ยังเป็น research preview เฉพาะ Max/Enterprise และตัวเลข 21-28% ที่ถูกกว่าเป็นการทดสอบของ Perplexity เอง

[3] [มุมสังเกต] ถ้าจะลอง AI เขียนโค้ดสไตล์นี้ จะเลือกแบบไหน: 1) โมเดลเดียวจบ 2) สลับโมเดลกลางงานหรือให้สองโมเดลช่วยกันตรวจ 3) ฝากงานยาวให้เอเจนต์ทำต่อหลังปิดเครื่อง 4) ยังใช้ของเดิมอยู่ คอมเมนต์เลข 1-4 บอกว่าตอนนี้ใช้เครื่องมืออะไร

#GapProgrammer #Perplexity #AICoding
