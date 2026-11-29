# SOP — สายพาน Watchdog × Rakazo (มาตรฐาน handoff ฉบับ 1.0 — 29 พ.ย. 2026)

เอกสารนี้ = มาตรฐานเดียวจริงของการส่งงานระหว่าง OpenBot (Watchdog/Critic) กับ Rakazo (Research Scout และทีม) ทุกฝ่ายต้องทำตาม ห้ามเปลี่ยน path/กติกาเอง

## สายพาน (in order)

```
06:30 ทุกเช้า — Watchdog (OpenBot, PHON-SERVER 24/7)
  อ่าน AGENT_BRIEF.md → browse หาข่าว → คัด 5 + ถกกับ Critic
  เขียน /data/outbox/YYYY-MM-DD.md  (จบหน้าที่ Watchdog ตรงนี้)
   ▼ (trigger จิ๋ว ทุก 15 นาที — ไม่ใช่คน, ไม่ใช่ LLM)
Research Scout (Rakazo) — dispatch one-shot ต่อไฟล์
  อ่าน digest แบบ READ-ONLY (ห้ามแก้ต้นฉบับ)
  เขียนผลรับที่ /mnt/inbox/watchdog-scout/<ชื่อไฟล์>.scout.md
  สร้างหน้าใน Research Topics DB (Status="รอเลือก") — ห้ามแตะ Content Drafts
   ▼
พรเลือกหัวข้อ (owner decision — ไม่มีใครเลือกแทน)
   ▼
หัวข้อที่ถูกเลือก → Content Drafts (Status="Phon picked")
  → dispatch AW เขียนบท (one-shot พร้อมบรีฟครบ)
  → Benz Critic ตรวจ (Chief routine 17:30 ทุกวัน) → ไม่ผ่าน = แก้ วนจนผ่าน
  → ผ่าน = ตั้ง Status="🟦 Ready"
  → Image Gen routine gen ปก + metadata (Slug/Alt Text/Filename)
     **เฉพาะ Status="🟦 Ready" เท่านั้น** (ห้าม gen ก่อน Critic ผ่าน)
  → พรอนุมัติเผยแพร่จริงเป็นขั้นสุดท้าย
```

## พาธทั้งหมด (เป็นโฟลเดอร์เดียวกัน 3 มุมมอง)

| ใครมอง | พาธ |
|---|---|
| Watchdog (container openbot-real) | /data/outbox |
| host / KhaoKlong | ~/hermes-agent/content-study/watchdog-inbox |
| Rakazo sandboxes | /mnt/hermes-agent/content-study/watchdog-inbox (**READ-ONLY**) |

ช่องทางเขียนของ rakazo = **/mnt/inbox** (host: ~/rakazo-inbox) — เขียนได้เท่านั้นที่นี่

## กติกาเหล็ก

1. ไฟล์ digest ต้นฉบับ = READ-ONLY ตลอดอายุสายพาน
2. ผลรับของ Scout = ไฟล์แยกใน /mnt/inbox/watchdog-scout/ เสมอ (mount /mnt/hermes-agent เขียนไม่ได้ — อย่าลอง)
3. ห้ามสร้างหน้าใน Content Drafts จากหัวข้อที่พรยังไม่เลือก (Image Gen กวาด gen ปกอัตโนมัติทุก 30 นาที เฉพาะ Status="Phon picked")
4. dispatch = one-shot ต่อไฟล์ (มี marker .dispatched กันซ้ำ)
5. ทุกงาน dispatch ต้องพร้อม prerequisite ครบ (schema/option/path) — ห้ามส่งแล้วให้ปลายทางถามกลับ
6. เก็บเข้า second brain: Categories + Law Alignment = ใยเชื่อมโยงหัวข้อ, Source = ลิงก์ต้นทาง/digest บน GitHub

## เจ้าภาพ

| ชิ้นงาน | เจ้าภาพ |
|---|---|
| AGENT_BRIEF.md (เกณฑ์) | KhaoKlong ร่าง — พรอนุมัติทุกครั้งที่แก้ |
| routine ของ Watchdog/Critic | พรตั้งผ่านแอป (อ้าง AGENT_BRIEF เสมอ) |
| dispatch script + timer | KhaoKlong |
| Idea DB entries | Research Scout |
| Content Drafts entries + ปก + บทความ | Topic Editor/Adduck Writer/Image Gen (หลังพรเลือก) |
| ทะเบียน SOP ฉบับนี้ | Chief รับรอง — แก้ได้เมื่อพรอนุมัติ |
