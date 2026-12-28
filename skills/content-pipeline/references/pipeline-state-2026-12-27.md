# สถานะ pipeline copy/GP/image (สรุปจากงานจริง 25–27 ธ.ค. 2026)

## กัน GP ซ้ำ — 4 ชั้น (ใช้ได้แล้วทั้งหมด)
1. copy task gate: query แถวคู่ด้วย FileName หรือ ContentID ก่อนสร้างเสมอ
2. copy_watcher: เช็ค GP ContentID ทั้งชุดก่อนยิง copy webhook
3. kb_guard (cron */10): เก็บแถว 🟨 Drafting อายุ >30 นาที + dedupe แถวซ้ำ ContentID 7 วันล่าสุด (UTC parse: split(".")[0] + calendar.timegm — ห้าม mktime)
4. verdict-arrival-watch v5: ตัด legacy copy path ทิ้งแล้ว — watcher = ตรวจปก/แจ้งเท่านั้น ห้ามสร้างแถว

## กติกาใน task copy node (workflow_nodes.fields_json — backup /data/outbox/backup-copy-fields-20261225.json)
- 🔒 กติกาสูงสุด: webhook ส่ง contentId มา = query สด Status ก่อนคัดลอก — ≠ 📥 = SKIP (status เปลี่ยนกลางทาง) — เพราะ relay มาถึงช้า (payload ล้าสมัย)
- 🚀 GATE จำกัด 3 วัน: query หน้า 📥 filter created_time ≥ วันนี้−3 วัน ห้าม query ทั้งฐาน (หน้าเก่า flip 📥 = webhook path จัดการ)
- schedule safety-net ของ copy = วันละครั้ง 08:30 (ไม่ใช่ */10) — main path = webhook

## hook CD fire
- เข้า 🏁 → ยิง content-image · เข้า 📥 ไม่มีปก → ยิง image แทน copy · 📥 มีปก → ยิง copy
- benz-collect เก็บเฉพาะ Benz Verdict จาก Benz ตัวจริง (SKIP ถ้าเป็นคำวิจารณ์ AI)

## content-image: QC 3-seed quota
- IG gen + QC ตรวจภาพจริง; ใช้โควตายิงครบ 3 seed แล้วยัง FAIL = หยุดรายงาน "รอเจ้าของตัดสิน" (ไม่ยิงเกินตามกฎ)
- QC-fail ปก CINETIC-V3 (20261224-cnt-cinetic-v3): รอบแรก FAIL ท่าเป็ด (แก้ทัน) · รอบ 2 FAIL โลโก้ Apple จาง + ม้วนฟิล์มมีรู — ค้างรอ owner: ใช้รอบ 2 / อนุมัติโควตาใหม่ด้วย prompt แก้ (ฝาปิดสนิท+ฟิล์มดำตัน) / ยกเลิก · ชุด QC-fail เก็บ covers/old/

## Critic CAP3
- ครบ 3 รอบไม่ผ่าน = คง 🔍 รอ owner (กติกา 19 ธ.ค.) — ทั้ง AW และ Critic ตอบ NO WORK ถูกต้องเมื่อหน้าอยู่ CAP3 (ไม่ใช่บั๊ก)

## RE Benz Verdict
- playbook 52 ข้อ (จาก verdict จริง 23 ฉบับ) ใช้จริงทั้ง AW STEP 0 + Critic STEP 0 · collector live 19 ธ.ค. · cron bnzrev001 ทุก 6 ชม. รายงาน NO NEW VERDICT (ยังไม่มี verdict ใหม่จาก Benz จริง) · เฝ้าระวัง: logic เทียบ timestamp ใน cron เขียนเทียบกับ max ตัวเอง = ให้ 0 เสมอ — verdict ใหม่มาจริงต้องตรวจใหม่
