# 📥 รอ copy flow + IG latch + block copy gotchas (3 ธ.ค. 2026)

## 📥 รอ copy flow
พร flip 📥 รอ copy ใน Content Drafts → watcher (`verdict-arrival-watch.sh`, cron `a281c1ed024e` 5m) สร้างแถวใหม่ใน Adduckivity Content → copy meta 9 ช่อง (ContentID/FileName/Excerpt/AltText/Slug/**Hashtag**/Law/SiteCategory + **Publish Date** = เวลา copy มีวินาที) + body (ตัดย่อหน้าแรก/รูป/ทุกอย่างตั้งแต่ `===========` ลงไป รวม Sources) + `#สรุปแบบวิศวกรเป็ด` → heading_2 ใหญ่ · **body ไม่เอาหัว/รูป/Sources** · Hashtags = AW owner

## ⚠️ IG latch bug (app-level)
image task โดน auto-cancel ทุกดอก (แม้เคลียร์ conversation) — ใช้ pool imagegen หรือให้พรพิมพ์ msg ตรงในแชท IG

## ⚠️ AW loop protocol (ยกเลิกถาวร)
ถอดจาก instruction + memory notes แล้ว — เฝ้าวงจรมี watcher ตัวเดียว

## ⚠️ Notion block copy gotchas
- `icon: null` → 400 — strip None-valued keys
- File Upload API: Notion-Version `2025-09-03`
- block-anchor ต้อง match #Adduckivity เท่านั้น (ไม่ใช่ # ทั้งหมด)