# Spec: Cross-post อัตโนมัติ FB + IG เมื่อ GP flip ✅

> ร่าง 18 ธ.ค. 2026 · spec สมบูรณ์แล้ว · ค้างรอ: Meta App + token จากพร (วางผ่าน n8n credentials UI)

## Trigger flow (owner hold คงอยู่)
```
CD ✅ (WP ลงแล้วโดย copy flow)
  → pipeline-bridge: GP ไป 🟦 Ready (ไม่ข้าม ✅ อีกต่อไป — หยุดรอมือพร)
พร flip GP → ✅ Published
  → pipeline-bridge: ยิง webhook → n8n cross-post workflow
       → FB: โพสต์รูปแต่ง + ข้อความ (template ด้านล่าง) + alt text
       → IG: โพสต์รูปแต่ง + caption + alt text
       → เขียนลิงก์โพสต์กลับ GP (ช่อง Facebook URL / Note)
```

## Template Facebook (spec สุดท้าย — อัปเดต 18 ธ.ค. v2: ที่มา = GP row เท่านั้น)
```
{Headline จาก GP}
.
{GP body blocks ก่อน divider =11 — hook/เนื้อหา/จุดคั่น/heading/hashtag ตามที่พรเรียบเรียง ไม่แตะง้องับ}
```
- ❌ ห้ามใส่ลิงก์ WP ในโพสต์ FB — FB จำกัดจำนวนลิงก์ต่อเดือน (โดนลิมิตอยู่แล้ว)
- ❌ **ห้ามดึงจาก Content Drafts** — ที่มา = GP row เท่านั้น (Headline + body + รูป)
- GP body มีโครงสร้างของพรอยู่แล้ว (hook → เนื้อหา → `.` คั่น → heading → hashtag ท้าย) — ยึดตามนั้นหมด
- จุดลอย = แยกบรรทัดตาม spec นี้ (surface FB ไม่ผูกกฎ Benz DNA จุดลอยของบท)
- รูป = **ไฟล์ใต้ divider ============ ใน GP body — พรใส่เป็น png (master)**:
  - Facebook = **png ส่งตรง ไม่แปลง**
  - Instagram = **แปลง png→JPEG** อัตโนมัติ (IG API รับ JPEG เท่านั้น)
  - WordPress = แปลง png→webp ตอนอัปบท (copy flow จัดการ)
- **Gate: ถ้าไม่มี divider =11 / ไม่มีรูป = flow รอ (ไม่โพสต์)**
- alt text = ยิงช่อง AltText ของ GP ตรง
- **Metadata รูปบน WP มาจาก GP ทุกช่อง:** alt=AltText · caption=Image Caption · description=Image Description · **title=Image Title (ห้ามใช้ Headline)**
- **หมวดหมู่ WP = GP "Site Category" → slug:** ⚙️ System Core→system-core · ⚖️ Decision Protocols→protocols · 🛡️ Survival Guide→survival · 🩺 System Awareness→system-awareness · 📚 Asset Library→library · 🛠️ Productivity Hacks→productivity-hacks · 🎬 System In Action→system-in-action · (Duck OS logs→duck-os-logs)

## Template Instagram (default — พรยังไม่แก้)
- caption = รูปแบบเดียวกับ FB (title + จุดลอย + เนื้อหา) — ลิงก์ไม่ใส่อยู่แล้ว (IG กดลิงก์ไม่ได้)
- รูป webp → jpg เหมือนกัน · alt text ยิงช่อง alt ของ IG
- บัญชี IG ต้องเป็น Business/Creator ผูกกับ Page

## Metadata mapping (ชุดเดียว → คนละช่อง)
| ข้อมูล | WP | FB | IG |
|---|---|---|---|
| รูปแต่งใต้ =11 | ✅ (webp) | ✅ (png ตรง) | ✅ (JPEG — แปลงอัตโนมัติ) |
| Title | ✅ หัวบท | บรรทัดแรกของข้อความ | บรรทัดแรกของ caption |
| เนื้อหา | ✅ บท | หลังจุดลอย | หลังจุดลอย |
| Hashtag | ✅ ในบท | มาในเนื้อหา (ไม่เติม) | มาในเนื้อหา (ไม่เติม) |
| Alt text | ✅ | ช่อง alt_text | ช่อง alt |

## Gate กันยิงเปล่า
- ก้อนรูปใต้ =11 ว่าง = flow รอ (ไม่โพสต์ ไม่ error) — รูปแต่งคือเงื่อนไขครบ

## สิ่งที่พรต้องเตรียม (ครั้งเดียว)
1. Meta Developer account + สร้าง App (ฟรี) — โหมด dev โพสต์ได้เลยสำหรับ admin ไม่ต้องรอ review
2. ต่อ FB Page (บัญชีแบรนด์ — API โพสต์ได้เฉพาะ Page ไม่ใช่โปรไฟล์) + IG Business/Creator
3. Token: Page Access Token (pages_manage_posts, pages_read_engagement) + IG token (instagram_content_publish) — **วางผ่าน n8n credentials UI เท่านั้น**

## งานฝั่งผม (พร้อมทำเมื่อได้ token)
1. bridge: เปลี่ยน mirror ✅ → หยุดที่ 🟦 + จับ flip ✅ ของพร → ยิง webhook n8n + แปลง webp→jpg
2. n8n workflow: webhook → ดึงข้อมูล GP → ประกอบ template → FB node → IG node → เขียนลิงก์กลับ Notion
3. ทดสอบจริง 1 แถว (โพสต์จริงครั้งแรกให้พรตรวจก่อนปล่อย auto)
