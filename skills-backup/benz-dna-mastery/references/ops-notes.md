# Ops Notes — กลไกที่ไม่ต้องอยู่ใน memory (อัปเดต 4 ธ.ค. 2026)

## Notion File Upload (ตั้งปกหน้าจริง/banner)
1. POST /v1/file_uploads {"mode": "single_part", "filename": ..., "content_type": "image/jpeg"} → ได้ id + upload_url
2. ส่งไฟล์: POST upload_url — multipart `-F file=@path;type=image/jpeg` และ**ต้องแนบทั้ง Authorization และ Notion-Version header** (ไม่แนบ Notion-Version = 400 missing_version)
3. PATCH pages/{id} {"cover": {"type": "file_upload", "file_upload": {"id": ...}}} — ถ้า attach ทันทีหลัง send อาจ fail → เว้น ~2 วินาที
4. ตอบกลับ cover.type = "file" (ไม่ใช่ file_upload) — อย่าใช้เป็นเงื่อนไข success ผิด (เคสจริง 4 ธ.ค.: นับผิดคิดว่า fail ทั้ง batch)

## คิว AW / task lifecycle
- tasks.prompt ถูก seal (rkz1:...) — ห้าม match งานด้วยเนื้อหา prompt ใช้ createdAt/id
- AW queued เกิน 24 ชม. = ขยะ (รอบ verdict หมดอายุ) → purge แล้ว watcher ยิงใหม่ด้วย verdict ล่าสุดเอง
- loop task "ระบบตรวจพบวงจร" = ปิดตายด้วย trigger block_loop_tasks ที่ DB (INSERT จะ RAISE EXCEPTION) — อย่าลบ trigger
- ยิง task/routine ผ่าน psql heredoc ที่มีภาษาไทยอาจตก encoding — ใช้ write_file + docker cp + psql -f แทน

## ปก/รูป
- Cover file: ~/rakazo-inbox/ig-{slug}/{slug}-cover-606x370.jpeg · property "Cover Image File" = ชื่อไฟล์ · Adduckivity DB title property = "Headline" (ไม่ใช่ Name)
- ปกจาก pool ComfyUI: vision QC ทุกใบ (เป็ดแคปแดง+แว่นดำ ไม่มีตัวอักษร) → crop/resize 606×370

## fleet
- fleet-chain = MiniMax→zen/kimi→gemma · fleet-mid = MiniMax→gemma · task แก้ verdict = gemma local ก่อน (ประหยัด+นิ่ง) · งานเขียนบทใหม่ = โซ่ใหญ่
- error ที่เจอ: "Stream ended without finish_reason" · "Model stream idle timeout" = fleet สะดุด → retry ได้ ไม่ใช่งานพัง

## Research Topics flow (ไอเดีย → บท)
- ต้นทาง: OpenBot agent เขียน digest ลง watchdog-inbox ตามสัญญาใน **AGENT_BRIEF.md** (ไฟล์เดียวกันฝั่ง openbot = /data/outbox) — format มี Hook / ไอเดียโพสต์ / CTA บังคับทุกหัวข้อ (ทีมเขียนใช้ต่อทันที)
- ingestion: dispatch-watchdog.sh เห็นไฟล์ใหม่ (marker .dispatched) → ยิง Research Scout — rerun = rm marker + รัน script ใหม่
- Scout โหมดทับของเดิม: หน้า Status=รอเลือก ที่ตรงหัวข้อ = PATCH ทับ (Note/Score/Hook/Post ideas/CTA) ห้ามสร้างซ้ำ · สร้างใหม่เฉพาะหัวข้อจริงใหม่
- cleanup รายวัน 09:00 โดย Scout: archive Status = ตัด + ส่งเขียนแล้ว (งานจริงอยู่ใน Content Drafts แล้ว) · ห้ามแตะ เลือกแล้ว/รอเลือก
- สถานะ "ส่งเขียนแล้ว" = Chief หยิบไปแล้ว (เปลี่ยนเป็นอย่างแรกก่อน dispatch = กัน dispatch ซ้ำ) — จบหน้าที่ของหัวข้อในฐานนี้
- property: Hook / Post ideas / CTA (rich_text) เพิ่มใน DB แล้ว — AW instruction มีกฎอ่านสามช่องนี้มาช่วยคิดไอเดีย