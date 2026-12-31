# Phon Mascot Spec (ร่าง — รอ owner ยืนยัน)

> ตัวตนใหม่ปี 2027 แทน mascot เป็ดขาว — สถานะ: ทดลอง gen แล้ว 4 รอบ, ยังไม่เข้า pipeline

## Identity formula (ตรงแบบเป็ด)
`a chibi 3D render mascot of a cute young Asian man named Phon, dark brown almost black curly hair, wearing a red baseball cap with a small white letter G embroidered on the front, brim raised half-raised, round dark navy glasses with clear lenses, mischievous cheerful face, open red hoodie jacket over plain white t-shirt, plain brown long pants, red and white sneakers, big head small body adorable proportions, single character alone in the frame, <scene>, no text, no letters, no words in image`

## ชุดล็อก (outfit lock)
- หมวกแก๊ปแดง ปีกเปิดครึ่ง + โลโก้ G ขาวเฉพาะหน้าหมวก (G ห้ามกระจายที่อื่น)
- แว่นกรอบเข้มน้ำเงิน เลนส์ใส
- ฮู้ดดี้แดงเปิด + เสื้อยืดขาวใน (ไม่มีซิป ไม่มีลาย)
- กางเกงขายาวสีน้ำตาลเปล่า
- รองเท้าผ้าใบแดง-ขาว

## ฉากที่ gen ทดสอบแล้ว (แบบเป็ด)
1. cards — ชี้พัดการ์ดขาว + ดาวทอง เฟือง teal (ฉากเรือธงของเป็ด)
2. monitor — นั่งหน้าจอดำเปล่าบนโต๊ะไม้
3. paperroll — ยืนข้างม้วนกระดาษมัดเชือก
4. reading — นั่งอ่านหนังสือ + ดาวทองลอย

## ปัญหาที่ยังเก็บไม่หมด (SDXL base + prompt ล้วน)
- G-spam: โลโก้ G กระจายทั้งตัว/ฉาก ถ้าไม่บังคับ "G เฉพาะหมวก"
- ฉากลอย: บาง seed ดันไปเป็นห้องเฟอร์นิเจอร์ (ต้อง negative room/furniture)
- กางเกงลอยสี (น้ำเงิน/แดง) บาง seed

## ทางเลือกยกระดับความนิ่ง
1. LoRA จากชุดที่ owner เลือก (นิ่งสุด — เทรนบนการ์ดในเครื่อง)
2. ติดตั้ง IPAdapter/InstantID + รูปถ่ายจริง (likeness หน้าพร)

## ข้อควรเข้า pipeline (เมื่อ owner ยืนยันเปลี่ยน mascot)
- Image Brief เขียนใหม่ (identity เป็ด → Phon) + QC checklist ใหม่ (ตัวละครชายหมวกแดง G แทน เป็ดขาว)
- กฎ QC "ไม่มีโลโก้" ต้องยกเว้น G บนหมวก (logo exception)
- ความสม่ำเสมอเพจ: ปกเก่าเป็ด ปกใหม่ Phon — ตัดสินช่วงเปลี่ยนผ่าน (ผสม/ตัดก้อนเดียว)
