# Notion Books Library Rebuild (28 พ.ย. 2026) + API quirks

## Notion API quirks (KhaoKlong env token)
- POST /v1/fileUploads → invalid_request_url (endpoint ถูกบล็อกสำหรับ token นี้ — แบบเดียวกับ append 400 ที่เจอก่อนหน้า)
- PATCH pages แนบ cover file_upload ด้วย token ตรง → object_not_found (file_upload ผูกกับ integration ที่สร้าง แชร์ข้ามไม่ได้)
- append block ประเภท child_database ผ่าน PATCH /blocks/{id}/children → ไม่รองรับ (สร้าง DB ในหน้าด้วย POST /v1/databases parent=page_id + is_inline:true แทน = ผลเหมือนกัน)
- image block align=center → API ไม่เปิด (ลองทั้ง 2022-06-28 และ 2025-09-03) — ปล่อยซ้ายตาม default (owner โอเค)
- Cover/Icon = attribute ระดับ page (body {"cover": ...}) ไม่ใช่ property; PATCH ใส่ใน properties แล้ว 400
- ใช้ได้ปกติ: สร้าง DB, query, PATCH pages (cover external), append paragraph/image block (มี after= สำหรับแทรกตำแหน่ง), archive, PATCH database schema, สร้าง relation แบบ single_property
- database templates ใน dropdown ปุ่ม New = API/connector สร้างไม่ได้ (UI เท่านั้น) — workaround: หน้าต้นแบบให้ duplicate

## Flow อัปปกเป็นไฟล์จริง (ผ่าน hosted Notion connector เท่านั้น)
1. โหลดปกจาก Amazon CDN: https://images-na.ssl-images-amazon.com/images/P/{ASIN}.01.L.jpg (User-Agent browser, ~58KB)
2. แปลง webp q85 (Pillow) — เล็กลง ~27% (owner สั่งใช้ webp ประหยัดพื้นที่)
3. connectors__notion__CREATE_FILE_UPLOAD (mode=single_part, filename .webp, content_type image/webp) — mode=external_url ก็ได้ถ้ามี public URL
4. connectors__notion__SEND_FILE_UPLOAD (file = local path ใช้ได้ หรือ file_content_base64)
5. แนบ: connectors__notion__UPDATE_PAGE cover={"type":"file_upload","file_upload":{"id":...}} (ต้องเป็น identity เดียวกับที่ create — token env แนบแทนไม่ได้)
6. single_part ไม่ต้อง COMPLETE (COMPLETE เฉพาะ multipart; external_url จะสถานะ uploaded เองเมื่อ import เสร็จ)

## Books Library rebuild (สถานะ 28 พ.ย.)
- DB ใช้จริง (ใหม่): "Books Library — 2026 Edition (Kindle rebuild)" = 426df8d8-8d8c-8123-92a9-f642e45693b9 (parent page Books 2aadf8d8-8d8c-806a-9a4c-d4109b790f60) — โครง property เดิมครบ + relations Ideas/Drafts/Knowledge/Clips แบบ single
- DB เก่า: 2ffdf8d8-8d8c-8096-934a-c05c3b5d93a0 = ห้ามแตะเด็ดขาด (owner อยากเก็บไว้ให้คนเข้าไปดู/กู้ข้อมูลเดิมได้)
- Backup DB: "Books Library — Backup 28 พ.ย. 2026" = 426df8d8-8d8c-8173-82d9-c13355c89b41 (252 rows ครบ, cover เก็บเป็น Backup Cover URL — ปกไฟล์จริงอยู่ใน db เก่า)
- ต้นทางข้อมูล: /home/rakazo/shared/kindle-library-full-2026-11-28.md (host: ~/hermes-agent/rakazo/shared/) — Kindle 221 เล่ม (ASIN ครบ, ใหม่ 63/มีแล้ว 158, omnibus 📦 6, ซื้อซ้ำ 2 คู่)
- Routine Book Keeper: cmxbook-rebuild-281128 (@once) — clone pilot เป็น row แรก + สร้าง 218 rows (ข้าม How Emotions Are Made, merge ซ้ำ 1 row/ชื่อ ใช้ ASIN แรก)
- โครงหน้าทุกเล่ม: block แรก = image ปก CDN → inline database "Chapter List" 6 ช่อง: Name(title), #(rich), Chapter Title (Original)(rich), Core Message (ฉบับ PHON)(rich), ผ่านฟิลเตอร์ 3 Laws ของ OPB(rich), Status(select ⬜ QUEUED/⏳ LOADING.../✅ INSTALLED)
- Energy Group = บอทประเมินเองตามพลังงานที่ใช้อ่าน: 🟢 G.1 เบา / 🟡 G.2 ปานกลาง / 🟠 G.3 ทฤษฎีหนัก / 🔴 Boss ตำราวิชาการ
- Tags = เลือกจาก tag ที่มีอยู่ใน db เท่านั้น; Year ใส่เฉพาะรู้จริง; Chapter List = TOC จากแหล่งจริงเท่านั้น (Open Library/สำนักพิมพ์) ห้ามแต่ง + ดึงบทเดิมของเล่มที่เคยติดตั้งกลับมาจาก db เก่า (อ่านอย่างเดียว)
- Pilot (อยู่ใน db เก่า ห้ามแตะ): How Emotions Are Made 426df8d8-8d8c-81e9-9641-c0e948421bbc — ปก webp 42.5KB อัปสำเร็จ, Energy 🟠 G.3
- Template row ใน db ใหม่: 📚 "Template — เล่มใหม่" 426df8d8-8d8c-8148-95dd-e07175f26d3a (owner จะผูกปุ่มเอง)
- ค้างรอ: Book Keeper สร้างครบแล้ว → ผมวิ่ง batch อัปปก webp ทั้ง db ใหม่ (ต่อเล่ม ~4 วิ) แล้วรายงาน
- md side: research/books/how-emotions-are-made/book.md ตามสเปก duck-brain (frontmatter/title/book/tags, นำไปใช้ 3-5 bullets, ≤300 คำ) commit aea3aac — เล่มใหม่ต้องทำ md ควบคู่ (duck-brain ingest จ. 09:00)

## อื่น ๆ
- MCP Notion 77 tools = ฝั่ง rakazo bots (native MCP ตามกฎ); โปรไฟล์นี้ใช้ hosted connector ผ่าน manage_connections
- GLM-5.4 มีใน endpoint (13 models) ใช้ได้กับ key เรา แต่ owner ตัดสินยังใช้ 5.3-flash ต่อ (5.4 = ช้า marathon-thinking, กินโควตา ~2×, multimodal; ยังไม่มี benchmark สาธารณะ)

## Owner work style (ยืนยันจากรอบนี้ — ยังใส่ USER.md ไม่ได้เพราะพื้นที่เต็ม ให้ย้ายขึ้นเมื่อมีที่)
- พรให้ข้าวกล้องเป็นหัวหน้าคิด/คุย/คุมงานมากกว่าลงมือ — งาน executor จ่ายลูกน้อง (Book Keeper ฯลฯ ผ่าน routine one-shot) ผมทำเฉพาะ pilot/ตรวจงาน/งานที่บอททำไม่ได้
- งานใหญ่/destructive ทวนแผนให้พรยืนยันก่อนเริ่มเสมอ (รอบนี้พรเช็ค "เราเข้าใจตรงกันไหม" 2 ครั้ง — โมเดลที่ถูกต้อง: backup เก่า → สร้าง db object ใหม่ โครงเดิม ไม่ reset ในตัวเดิม)
