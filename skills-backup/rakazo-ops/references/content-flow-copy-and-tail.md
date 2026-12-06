# Content flow — 📥 รอ copy + ท้ายบท + Hashtag/Image Brief (decree owner 3 ธ.ค. 2026)

(หมายเหตุ: กฎชุดนี้ควรถูก fold กลับเข้า content-pipeline / content-notion-ops โดย curator — สอง skill นั้นอยู่นอกชุดที่ skill_manage จัดการใน profile นี้)

## สถานะ 📥 รอ copy — สร้างแถวใหม่ใน Adduckivity Content เสมอ

Trigger = owner flip หน้า Content Drafts เป็น 📥 รอ copy → Hermes **สร้าง row ใหม่ทุกครั้ง** (ห้าม match/reuse หน้าเดิม — หน้าเดียวกันอาจมี 2 row จากคนละที่มา เช็คเป้าหมายจากลิงก์ที่ owner ส่ง ไม่ใช่ชื่อ): Headline = ชื่อบท, Status `🟨 Drafting`, Type `🔴 Core`, `Draft Link` = URL หน้า Content Drafts

- meta ชุดเต็ม: ContentID · FileName · Excerpt · AltText · Slug · **Hashtag** · Law Alignment → `Law / Category` · Categories → `Site Category`
- body copy โดย**ตัด 3 อย่าง**: ① ย่อหน้าแรก (ส่วนหัว) ② image block ทุกใบ (ปก owner วางเอง) ③ ทุกอย่างตั้งแต่บรรทัด `===========` ลงไป (รวม Sources) — boundary = block `===========`; ถ้าหน้ายังไม่มีเส้น ใช้ block ที่ขึ้นต้น `Sources เปิดตรวจ`
- ถ้าหน้าปลายทางที่มีอยู่แล้วขัดแย้ง ให้ยืนยัน target กับ owner ก่อนเขียน (เคสจริง: GSC มี 2 หน้า ผม copy ลงหน้า stub จน owner งง)

## ท้ายบท — ลำดับบังคับ

`ย่อหน้า Law → ย่อหน้า Hashtags → บรรทัด =========== → Sources header → bullets ลิงก์ต้นทาง` — Sources ต้องอยู่ใต้เส้น `===========` เสมอ ห้ามวางก่อน hashtag; กฎนี้ลง instruction AW แล้ว และ retrofit หน้าเก่าได้ด้วย: อ่าน tail blocks → เก็บ rich_text ต้นฉบับ (ลิงก์คงอยู่) → ลบเฉพาะ id ที่เก็บไว้ → append ใหม่ตามลำดับ

## Hashtags + Image Brief — ความเป็นเจ้าของ

- **Hashtag** = property ใหม่ใน Content Drafts — AW เป็น owner: ทุกบทมี `Hashtags:` ใน md (ฐาน `#Adduckivity #DuckOS #NeuroDivergent` + แท็กหมวด + 2-3 แท็กหัวข้อ รวม ≤8) และเติมช่อง Notion · watcher เติมให้อัตโนมัติจาก md ตอน meta ขาด (meta = 9 ช่อง รวม Hashtag)
- **Image Brief** = property ที่ IG ใช้เป็นเงื่อนไขก่อน gen (ไม่มี brief = IG ข้ามงานตามกฎตัวเองแล้วรายงานเงียบ ๆ — run จบแบบ no-op) — หน้าไหนจะให้ gen ปก ต้องมี Image Brief (EN concept + mascot + กฎแบรนด์ + เว้นที่ title บน-ล่าง) ก่อน dispatch

## Transport บทเรียนจากรอบ retrofit (ใช้ร่วมกับ content-notion-ops)

- `PATCH /v1/blocks/{page}/children` รับ `"after": "<block_id>"` สำหรับแทรกตำแหน่ง (ไม่ต้องลบ-ย้ายทั้งท้าย) — anchor ด้วย block ก่อนจุดแทรก
- **anchor ต้อง unique เป๊ะ:** `startswith("#")` จับ `#สรุปแบบวิศวกรเป็ด` (header ที่ขึ้นต้น #) ผิดเป็นบรรทัด hashtag → sweep ลบทั้ง สรุป paras + hashtag จริงของ 6 หน้า — ใช้ prefix `#Adduckivity` เท่านั้น + เก็บ block id ที่จะลบก่อนลบ + audit หลังแก้: `[สาระ]` ×1, `#Adduckivity` ×1, `===========` มี, ลำดับ hashtag < `===========` < Sources
- กู้คืนเนื้อหาที่หาย = อ่านจาก md (SSOT) เสมอ: สรุป paras อยู่ระหว่าง `#สรุปแบบวิศวกรเป็ด` กับ `Sources เปิดตรวจ`, hashtag = บรรทัด `#Adduckivity...` ท้าย md
- copy block ข้ามหน้า: strip null-valued keys (`paragraph.icon: null` → 400) + strip `plain_text` จาก rich_text