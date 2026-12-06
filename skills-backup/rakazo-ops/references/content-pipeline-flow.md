# วงจร content pipeline (owner ruling — one-way, บังคับใช้)

## Status machine

🔍 Benz review (Benz Critic ≤3 รอบ) → 🟦 Ready = ขั้นเตรียม: meta 8 ช่อง + ไฟล์ปกต้องครบ **ก่อน** owner ส่ง Benz DNA (watcher เตือนปกขาดที่ 🟦) → 🧬 DNA review → 🔧 แก้ตาม verdict (watcher ยิง AW auto) → 🧬 รอบยืนยัน → 🏁 พร้อมโพสต์ (owner flip เองเมื่อ Benz เขียน "ยืนยัน: ผ่าน" — ห้าม auto-flip ขั้นนี้) → 📥 รอ copy (owner flip เอง) → Hermes copy meta+body ลง Adduckivity Content (ตัด image block — ปก owner วางเอง) → owner publish เว็บ (หน้าฝั่ง Adduckivity = ✅ Published) → watcher flip Content Drafts หน้าคู่เป็น ✅ Published ตาม (หาคู่จาก Draft Link ย้อนกลับ)

## ความเป็นเจ้าของ (สิทธิ์แก้ไข)

- **AW = body เท่านั้น** (เขียน/แก้ md แล้ว sync เป็น body blocks): ห้ามแตะ properties ใด ๆ ทั้ง meta/Status/Benz Verdict
- การเติม meta = งาน mechanical ของ Hermes จาก md frontmatter (SSOT) — ไม่ dispatch AW
- หน้าใน Adduckivity Content DB = Hermes แก้ได้คนเดียว (owner ไม่เชื่อใจบอทตัวอื่นแตะหน้า content จริง)
- ทุกสถานะที่เปลี่ยนเข้าขั้นสำคัญ (🏁 / 📥 / ✅) = owner flip เอง; watcher ตรวจ + ทำงานตามเหตุการณ์ flip เท่านั้น

## งานดูค้าง/สถานะวิ่งวน = เช็ค instruction ของบอทเองก่อนเสมอ

บอทอาจมี self-watchdog protocol ยุคเก่าฝังใน instruction ของตัวเอง (เงื่อนไขเช่น ค้างสถานะ >30 นาที + Benz เงียบ >40 นาที → self-dispatch) แล้วยิงวนทุก ~10 นาที เมื่อหน้า "ค้าง" ที่แท้จริงคือการรอขั้นถัดไปตาม flow ใหม่ (เช่น 📝 รอปกจาก IG ที่ยังไม่กลับมา)

หลักสืบสวน:
1. tasks ทั้งหมดถูกสร้างใน threadId เดียวกัน = self-dispatch (บอทยิงตัวเอง)
2. เทียบ timeline ของ runs กับเงื่อนไข stall ที่พิมพ์อยู่ใน prompt ของ task
3. grep instruction ของบอทหา protocol เก่า (loop/watchdog/ค้าง) — แก้ที่ instruction ของบอท ไม่ใช่ไล่ลบ watcher ภายนอก

## การ copy ไป Adduckivity Content (📥 trigger)

- หาหน้าปลายทาง: Draft Link (URL ของหน้า drafts) → ContentID → FileName ตามลำดับ ไม่เจอค่อยสร้างใหม่
- เติมเฉพาะ property ที่ว่าง (ContentID, FileName, Excerpt, AltText, Slug, Law / Category, Site Category) — ห้ามทับค่าที่ owner ตั้งไว้ (Platform/Hashtag/Publish Date/Site URL = โดเมนของ owner)
- body: GET children → clean → append ไม่เกิน 90 blocks/request, **skip image block ทั้งหมด** (ปก owner วางเอง)
- สถานะทั้งสองฝั่งห้าม flip หลัง copy — ผลลัพธ์รายงาน owner ในแชท

## Notion transport pitfalls (ใช้กับทุก step ในไฟล์นี้)

- Database QUERY filters ใช้ `{"select": {"equals": "<ชื่อ>"}}` — รูป `{"name": ...}` เป็น syntax ของการเขียน property หน้าเท่านั้น ใส่ใน query แล้ว 400 (`body.filter.select.equals should be defined`)
- เพิ่ม option ให้ Status select: PATCH ที่ database ด้วยอาร์เรย์ options เต็ม (เดิม + ใหม่ พร้อม description) — ไม่ใช่ส่ง option ใหม่ตัวเดียว
- block จาก GET children ที่ append กลับต้อง strip null-valued keys (`icon: null` → 400 `paragraph.icon should be an object or undefined`) และ image block ห้าม append กลับโดยไม่มี file_upload/external — ตัดทิ้งตาม flow ข้างบน
- เงื่อนไข 8 ช่อง meta ที่ต้องครบ: Excerpt, Categories, Law Alignment, Content ID, Filename, Source, Platform, Alt Text (EN) — เติมจาก md ฝั่งบทความ (block meta Key: value บรรทัด 30-50 ของไฟล์) ไม่ใช่จาก Notion