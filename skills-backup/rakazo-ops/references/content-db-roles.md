# Content DB role/lifecycle rules — fleet bots (owner decrees)

โจทย์: กติกาความเป็นเจ้าของและ lifecycle ของฐาน Notion ฝั่งคอนเทนต์ ที่บอท fleet ต้องยึด — เสริมจาก Flip ownership decree ใน SKILL.md (ซึ่งห้าม process แตะ body นอกกติกา flip) และ fold 552-553 ของ content-pipeline

## Adduckivity Content DB — Hermes แก้คนเดียว (owner decree)

- **Content Drafts = บอททุกตัวแก้ได้ตามปกติ / Adduckivity Content (`303df8d8-8d8c-8013-baa1-c2fd25e7c9a5`) = หน้า content จริงของ owner — Hermes เท่านั้นที่แก้ได้** owner ไม่เชื่อใจบอทตัวอื่นพอให้แตะหน้าสิ่งพิมพ์จริง; บอทไหนต้องการให้ข้อมูลถึงหน้านั้น ส่งผ่าน Content Drafts แล้วให้ Hermes ย้ายเอง
- **AW = body เท่านั้น** (เขียน/แก้เนื้อหาผ่าน md→sync) — ห้ามแตะ properties ทุกช่อง (meta/status/Benz Verdict) ทุก dispatch ที่เกี่ยว meta ต้องเขียนกฎนี้กันหน้า มิฉะนั้น AW sync ทับ properties ตาม parity ของมันเอง — meta เป็น SSOT ที่ md frontmatter ของ AW แต่ตัวเขียนลง Notion = Hermes (mechanical copy เท่านั้น ไม่ใช้ LLM เดา)
- ทางเข้าหน้า site จากฝั่ง Drafts = สถานะ **📥 รอ copy** (owner flip เอง) → watcher copy meta (เติมเฉพาะช่องว่าง) + body (ตัด image block — ปก owner วางเอง) — รายละเอียด branch อยู่ `references/fleet-routing.md` state machine

## Research Topics — cut-archive = Research Scout

- row ที่ owner ตัด (Status `ตัด`) — **Scout จัดการ archive เอง**: เขียน `Note` = `ตัด {วันที่} (พร) — {เหตุผล}` แล้วคง Status `ตัด` เป็น terminal state **ห้ามลบหน้า**
- ห้ามหยิบ topic ที่โดนตัดกลับมาเสนอใน digest ถัดไป — `Note` คือความจำกันเสนอซ้ำของ scout

## Products DB — Product Lead เป็นเจ้าของ; row เกิดตอน "ตัดสินใจขึ้น product"

- **PL สร้าง row เองอัตโนมัติ ณ จุดอนุมัติ** (คำสั่ง "ขอ metadata" = ทางเร่งเฉพาะเคส ไม่ใช่ trigger หลัก) พร้อมผูก `Drafts` relation — row ที่ถูกต้องต้องเกิดขึ้นเอง ไม่ใช่รอใครสั่ง
- ความคืบหน้าเขียนในหน้า row: **AW** อัปเดตบท/`Done`, **IG** แปะไฟล์ปกลง `Cover` — row = หน้า tracking รวมของ product นั้น
- **IG ห้ามรายงานสถานะ product เอง** — ยังไม่มี row = product ยังไม่ถูกเริ่ม ต้องรายงาน "ยังไม่มี row" ไม่ใช่ "product กำลังดำเนินการ"; สถานะ product มีที่เดียวคือ row ของ PL
- Benz verdict ยังอยู่บนหน้าบทความ (fold 552) — ไม่ทับซ้อนกับ row

## Cover self-gen bypass — ปิดลูป IG ทุกครั้ง

- ภาพปกที่ gen นอก IG (เช่น Hermes self-gen ตาม approval) **ไม่ปรากฏใน cover-index.json ของ IG** — autopilot ยังถือว่าบทนั้นยังไม่มีปก แล้วกลับมา flip สถานะ/คิวทับสิ่งที่ owner จัดไว้ (state machine สองตัวยืนหลังหลักกัน ฝั่งไหนยิงทีหลังชนะ)
- → หลัง self-gen ทุกครั้งต้อง **reconcile ฝั่ง IG**: dispatch ให้ IG บันทึกไฟล์+พาธลง cover-index ของตัวเอง หรือตกลงเขตแดนชัดเจนว่าบทนั้น IG ไม่แตะ — ห้ามปล่อยค้างโดยทั้งสองฝั่งไม่รู้เรื่องกัน
- รายละเอียด self-gen ทั้งหมด (unit/graph/QC) อยู่ที่ content-pipeline `references/cover-image.md` §8 — canonical copy; ไฟล์นี้เก็บกฎ fleet-side
