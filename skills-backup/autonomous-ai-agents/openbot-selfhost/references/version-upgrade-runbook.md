# Runbook: อัปเกรดเวอร์ชัน OpenBot + การจัดการ run ซอมบี้

หลักครอบงำ: **ไฟเขียว (HTTP 200) ไม่ใช่งานจริง** — หลังยิง webhook/fire ทุกครั้ง ต้องยืนยันด้วยหลักฐานการทำงานจริง (slot โมเดล busy, usage record เกิดใหม่, CD status ขยับ) ก่อนสรุปว่าระบบทำงาน

## ก่อนอัปเกรด
- **ห้ามอัปเกรดมิด-run** — การ recreate container ตัด run ที่กำลังวิ่งทิ้งเสมอ เลือกหน้าต่างระดับ run จาก workflow_runs แต่ถ้า agent ติดอยู่กลาง turn และมองไม่เห็น STOP_NOW นาน 30+ นาที ทางออกที่ owner อนุมัติคือ hard `docker compose up -d` เลย: fact-pack + CD page คือ source of truth, ร่างสร้างใหม่ได้, แล้วกวาด run ซอมบี้หลังสลับ — อย่ารอเพลินจนค้างทั้งสายพาน
- **เวอร์ชันของเรา = nightly-labs รูปแบบ yyy.z.w (เช่น 0.94.0 → 0.95.0)** — tag แบบ `1.3.2` ที่โผล่ในการค้นหาคือของ CopilotKit npm ชื่อซ้ำ ห้าม pin/pull เด็ดขาด (ไม่งั้น pull ของเจ้าอื่นมาทั้ง image)
- pre-pull image ใหม่ล่วงหน้า (pull ไม่กระทบ container ที่วิ่ง) แล้วตอนสลับจะเหลือแค่ `docker compose up -d` ~30 วิ
- สำรอง DB ด้วย sqlite backup API ใน container (ไม่ใช่ cp ไฟล์ดิบ — กัน torn pages) แล้ว docker cp ออกมาเก็บ host
- pin tag ใน compose.yaml (ห้าม latest) เพื่อให้ rollback ชัด

## หลังอัปเกรด (เรียงตามลำดับ)
1. พิสูจน์ tag บน container (`docker inspect .Config.Image`)
2. **เช็ค model binding ทุก agent ใน projection_agents** — การอัปเกรดเวอร์ชันใหญ่สร้าง thread/binding ใหม่ = กลับ default เสมอ เทียบกับค่าที่ตั้งใจไว้และแก้คืนทันที
3. ยิง webhook healthcheck 3 ครั้ง = HTTP 200 ครบ = secrets รอด
4. เช็ค scheduler: workflow_triggers.next_due_at เดินต่อ + grep boot log จัดหมวด (noise เก่าที่รู้จัก vs ปัญหาใหม่)
5. Mac app ต้อง ⌘Q จริงแล้วเปิดใหม่ — แค่ปิดหน้าต่าง push pipe ยังตายเงียบ
6. ยืนยัน run ถัดไปตามตารางวิ่งจบปกติ แล้วจึงปิดงาน

## Run ซอมบี้ (ตัวบล็อกที่แพงที่สุด)
- **อาการ:** workflow_runs สถานะ 'running' นานผิดปกติ แต่ slot โมเดลว่างหมด + agent_usage_records ไม่มี call ใหม่ใน 30+ นาที = ซอมบี้ (app รีสตาร์ทแล้วลืมปิดสถานะเก่า)
- **ซอมบี้ block fire ใหม่ผ่าน overlap guard:** ยิง webhook ได้ 200 แต่ run ไม่เกิด — เช็คซอมบี้ก่อนเสมอเมื่อ fire แล้วไม่เห็น run ใหม่ภายใน 2-3 นาที
- **วิธีตัด:** `UPDATE workflow_runs SET status='stopped', ended_at=<utc> WHERE number=<N> AND status='running'` — ตัดด้วย number ตรง ๆ (บางรอบ query ด้วย run_id/ชุด filter อื่นไม่เจอ)
- ระวังตัดพลาดตัวที่กำลังทำงานจริง: ตัดได้เฉพาะเมื่อพิสูจน์แล้วว่าไม่มี activity จริง (slots ว่าง + usage ว่าง)

## STOP_NOW (หยุด bot แบบไม่หายงาน)
- **แยกไฟล์ต่อ agent**: STOP_NOW-AW.md / STOP_NOW-CRITIC.md — ห้ามไฟล์รวม เพราะ agent ที่ผิดตัวจะหยุดตามและไม่กลับมา (protocol เต็ม + monitor race-guard อยู่ที่ references/context-hygiene-monitors.md)
- ไฟล์ STOP_NOW แบบ global มีผลกับ agent ทุกตัวที่อ่านเจอ — agent บริสุทธิ์จะหยุดตามด้วยและไม่กลับมาเอง (เคยทำ Critic หยุดค้าง ~2.5 ชม. ก่อน dispatch ถัดไปมาแตะ)
- การกลับมาหลังหยุดไม่ automatic — ต้องมี dispatch/task ใหม่มาแตะ จึงจะวิ่งต่อ
- **รุ่น 2** (template: `~/hermes-agent/scripts/outbox-templates/STOP_NOW-v2-template.md`): เขียน handoff → archive session → เปิด session ใหม่อ่าน handoff แล้วทำงานต่อ → ลบไฟล์เอง (consume) → agent ตัวอื่นที่ไม่ใช่ตัวบวมทำงานต่อปกติ — ลดช่องว่างหยุด-กลับมาจากชั่วโมงเหลือนาที

## ลำดับ query เวลาสอบสวน (ใช้บ่อย)
```sql
-- run ล่าสุด
SELECT number, workflow_id, status, started_at FROM workflow_runs ORDER BY rowid DESC LIMIT 5;
-- นับ run ที่กำลังวิ่ง
SELECT count(*) FROM workflow_runs WHERE status='running';
-- binding ทุก agent
SELECT agent_id, model FROM projection_agents ORDER BY agent_id;
```
usage ต่อ agent (พิสูจน์ activity จริง):
```sql
SELECT occurred_at, model FROM agent_usage_records WHERE agent_id LIKE 'agent-XXX%' ORDER BY occurred_at DESC LIMIT 5;
```