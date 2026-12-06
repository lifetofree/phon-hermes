# Fleet ops lessons — บอท, งานค้าง, การแก้พฤติกรรม (จาก ops จริง)

## แก้พฤติกรรมบอท = สองชั้นเสมอ (instruction + memory)

แก้แค่ instruction ใน bots table ไม่พอ — บอทมี memory notes แยกใน container (เช่น `/home/rakazo/shared/aw-notes/aw-memory-notes.md` ของ AW) ที่เก็บ protocol เก่าไว้และยังทำตามต่อ แม้ instruction แก้แล้ว → grep memory notes ด้วย keyword ของพฤติกรรมที่ผิด ลบ/แทนที่ section นั้น แล้วเขียนกฎ "ยกเลิกถาวร + ใครรับผิดชอบแทน" ลงในจุดเดิม เสมอ

## Single-watcher (owner ruling)

บอททำงานเนื้อหาอย่างเดียว — ห้ามบอทมี self-watchdog ยิง task ตัวเอง/บอทอื่นตาม "งานค้าง" (เคสจริง: AW ยิง task วนตัวเองทุกชั่วโมง + ยิง Benz Critic ตรงจน Benz งงถามกลับ) — เฝ้า flow = watcher ของ Hermes ตัวเดียว; Benz Critic รับงานจาก Chief routine + flow Benz DNA เท่านั้น · owner ยืนยัน: "ไม่เชื่อใจบอทตัวอื่น ให้ Hermes เป็นคนย้าย/คัดลอก" — งานสถานะ/metadata ของหน้าจริง = code ของ Hermes (deterministic script) ไม่ใช่ LLM ของบอท

## ลูกน้องทำงานของลูกน้อง (owner preference)

Hermes ไม่ลงมือทำแทนบอทที่เป็นเจ้าของงาน (เช่น gen ปกแทน Image Gen) — แก้ blocker ให้บอททำงานได้ (ข้อมูลที่ขาด, สิทธิ์, config) และให้ owner อนุมัติข้อยกเว้นเมื่อจำเป็น; ข้อยกเว้นที่อนุมัติครั้งเดียว ≠ อนุญาตถาวร · ทางลัดที่ owner อนุมัติสำหรับปก: ก่อนสั่ง gen ใหม่ ค้น pool เดิมก่อน (`~/ComfyUI-Shared/output/imagegen/` — มี seed เก่าหลายชุดต่อ slug; เลือกด้วย vision แล้ว resize 606×370) — ได้ปกโดยไม่ต้อง gen

## ยกเลิก task/run ที่ติด (รูปแบบเต็ม)

`UPDATE tasks SET status='failed'` + `UPDATE runs SET status='failed', error='<เหตุผล>', "leaseOwner"=NULL, "leaseExpiresAt"=NULL` — ปลด lease ทุกครั้ง ไม่งั้น worker ไม่รับงานใหม่; ตรวจซ้ำด้วย COUNT หลังยิง; ถ้า task ถูกยิงซ้ำโดย protocol อื่น ต้องไปตัด protocol ต้นทางก่อน ไม่งั้นมันกลับมาใหม่ทุก tick

## IG image tasks latch (app-level)

การ์ด image task ของ IG โดน auto-cancel ด้วย note canned ("Phon closed the image task...") ทุกดอกหลัง owner ปิดครั้งแรก — แก้จาก DB ไม่ได้ (เคลียร์ conversation + owner พิมพ์เองก็ยังโดน) · ทางผ่านที่เคยได้ผล = owner พิมพ์ข้อความสั่งตรงในแชท IG (run เริ่มทันที) · ทางเลือกสุด = ใช้รูปจาก pool เดิม · ก่อนบอก IG ว่า "ComfyUI ไม่พร้อม" ให้ curl `http://172.18.0.1:8190/system_stats` จากใน container (มุมมองของ IG) และจาก host — มักพร้อมอยู่แล้ว · 'Bot has no computer' ≠ เครื่องดับ — เช็ค `bots.computerId` + `computers.state` ก่อนสรุป

## AW sync md→Notion — ห้ามแตะหน้าขณะ 🔧

AW ทำงานแบบ md = SSOT แล้ว sync ทับหน้า (parity token-for-token) — ขณะหน้าอยู่สถานะ 🔧 แก้ตาม verdict ห้ามแตะ body/properties ของหน้านั้นจากฝั่งอื่น (sync จะทับหรือถูกทับ) — จับด้วย watcher จนสถานะออกจาก 🔧 แล้วค่อยแก้ · วัดความคืบหน้าของ AW ด้วย mtime ของ md + runs."updatedAt" (ไม่ใช่สถานะหน้า)

## คิวยาวของ AW = ปกติ

Benz DNA ให้ verdict หลายบทพร้อมกัน = คิวแก้ยาว — AW ไล่ทีละบท: เขียน md → readback (notion-readback-*.md) → บทถัดไป; วัด progress ด้วยไฟล์ readback ใหม่ ไม่ใช่สถานะหน้าใบเดียว

## อัปเดตเวอร์ชัน self-host (image deploy)

ตัวตั้ง = `RAKAZO_IMAGE_TAG` ใน `~/rakazo/.env` — อาจเป็น `sha-<commit>` ติด pin ไว้ ไม่ใช่ release ล่าสุด; เช็คเวอร์ชันจริงจาก GitHub releases ของ upstream และเมื่อ owner เรียกเลขอย่าง "0.2" ให้ตรวจ release list ก่อนว่าหมายถึง tag ไหน · ลำดับ: backup `.env` ก่อน (rollback anchor) → `cd ~/rakazo && RAKAZO_IMAGE_TAG=vX.Y.Z bash install-images.sh` — script เก็บ `.env` เดิมไว้ (เติมเฉพาะ key ที่ขาด), ดาวน์โหลด compose ของ tag ใหม่มาแทนเสมอ (compose เปลี่ยนตามเวอร์ชัน — ห้ามรัน image ใหม่บน compose เก่า), pull แล้ว `up -d --wait` ทุก service; migrate รันเองก่อน api ขึ้น healthy · run ที่กำลังวิ่งรอด (worker หยุดแบบ graceful รอ job จบ) แต่ run ที่ dispatch ระหว่างหน้าต่างสลับตาย — ห้าม dispatch ขณะอัปเดต และหลังจบให้ re-dispatch งานที่ run failed ในช่วงนั้น (`runs.error` = model/transport error หลัง swap พอดี) · ยืนยันก่อนรายงาน: `docker inspect rakazo-worker-1 --format '{{.Config.Image}}'` = tag ใหม่ + ทุก container healthy จาก `docker ps --filter name=rakazo` · desktop app/browser ฝั่ง owner แค่ refresh — server swap ไม่แตะ · rollback = คืนค่า tag เดิมจาก backup แล้วรัน script ใหม่

## Research Topics lanes + กัน dispatch ซ้ำ (status-before-dispatch)

Scout routine รายวัน archive ทุกหน้า Status=ตัด (PATCH `archived: true` — ห้ามลบถาวร; หน้า archived หายจาก query ปกติเอง) · Chief routine รายวันหยิบทุกหน้า เลือกแล้ว → **เปลี่ยนสถานะเป็น ส่งเขียนแล้ว ก่อน dispatch เสมอ** — dispatch ที่ไม่ mark แหล่งทิ้งไว้จะยิงซ้ำเมื่อ fleet ดึกล้ม (topic เดียว dispatch ×3) — กติกานี้ใช้กับทุก routine ที่กินคิวซึ่งแทนด้วยสถานะ · design decree ของ coordinator routine prompt ("อย่าให้มันงง ขอแบบให้มันชัดๆ — มันชอบงงบ่อยๆ"): สเต็ปเลขกำหนดลำดับตายตัว ไม่มีจุดให้ตัดสินใจเอง, flip สถานะเป็นสเต็ปแรก, เจอชื่อซ้ำในปลายทาง = ข้าม+รายงาน ไม่สร้างซ้ำ, ห้ามแตะสถานะอื่น, ไม่มีงาน = จบเงียบ · cron routine ของบอท query Notion ผ่าน integration ตัวเองได้ปกติ — ต่างจาก native WATCH trigger ที่ยังใช้ Notion ไม่ได้; อย่าสรุปว่า lane Notion ทำใน rakazo ไม่ได้

## Notion query traps (เช็คก่อนสรุปผล)

ผล query ปกติไม่รวมหน้า archived — นับสถานะ/"เหลือเท่าไร" จาก query เปล่าได้เฉพาะ non-archived เสมอ · ระบุตัวหน้าด้วย ID ไม่ใช่ prefix ชื่อ — สองบทชื่อ hook ใกล้กันมักมีอยู่จริง และ match ด้วย prefix เงียบ ๆ สรุปผิดว่าบทผิดตัวโดนย้ายถอยหลัง · ชื่อ property title ต่างกันต่อฐาน: Content Drafts = `Name`, Adduckivity Content = `Headline` — อ่าน `GET /databases/{id}` ก่อนทุกครั้ง; อ่านชื่อที่เดามา = ได้ string ว่างที่หน้าตาเหมือน "แถวสร้างใหม่ไม่มีชื่อ" (false alarm ที่หลอม audit ทั้งรอบ)

## Book queue — mid-run rule change & coverage sweep

When a queue rule changes MID-RUN, fix both ends: bulk-UPDATE the not-yet-fired routines' prompts (one REPLACE across the fleet, verify the affected-row count), then stagger a re-queue of exactly the already-skipped books behind the main queue — books skipped under an old rule never re-enter on their own. Run the missing-section coverage sweep ONLY after the queue fully drains (running=0): a sweep taken mid-queue captures only books finished by then, and every book completing later is skipped forever (a 53-book re-queue built from a mid-queue snapshot left 76 books missing because 23 finished after the snapshot). At final QC split the misses into never-got-the-fixed-rule (re-dispatch immediately, they heal) vs got-the-fixed-rule-and-still-skipped (genuinely unverifiable TOC → owner decision list). Retry a lone transient-timeout failure immediately with a fresh one-shot for that book instead of carrying it to the report as a permanent miss.
