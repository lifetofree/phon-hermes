INSERT INTO routines ("id","spaceId","botId","userId","name","prompt","active","notify","crons","updatedAt")
VALUES (
'cmxbook-qc-291129',
'47b98329ab2ebec3a6bb65c2ca2e240a',
'cmwm544ssye4hp7viaz6tjv9g',
'Y4aTxhNrF9OTEEwLDx9zqqQ0yNYK1wKp',
'Book Keeper 29 พ.ย. — Phase QC: สแกนซ้ำเรื่องปกผิด + เล่มซ้ำ [โหมด: ประหยัด]',
'[โหมด: ประหยัด] งาน: QC ฐาน Books Library ฉบับใหม่ (426df8d8-8d8c-8123-92a9-f642e45693b9) หลัง phase สารบัญเสร็จ — native notion MCP เท่านั้น (ฐานเก่า 2ffdf8d8-8d8c-8096-934a-c05c3b5d93a0 ห้ามแตะ)

ตรวจ 2 อย่าง:
1) เล่มซ้ำ: ดึงทุกแถว normalize ชื่อ (ตัดช่องว่าง/ตัวพิมพ์/ตัด Subtitle ออก) — ชื่อเดียวกันเกิน 1 แถว = ซ้ำ → เก็บแถวที่ข้อมูลครบกว่า (มีปก/มี Source URL) และ ARCHIVE แถวที่เหลือ (soft delete ห้ามลบถาวร)
2) ปกไม่ตรง: แถวไหน Source URL (ASIN) ไม่ตรงกับปกที่แสดง (image block URL ในหน้า มี ASIN ต่างกัน) = ปกผิด → แก้ image block URL เป็น https://images-na.ssl-images-amazon.com/images/P/{ASIN ของแถวนั้น}.01.L.jpg — แถวไหนไม่มี image block เลย = เติมให้ด้วยสูตรเดียวกัน

รายงานจบ (Telegram DM): เล่มซ้ำเก็บ/ทิ้งกี่คู่ (รายชื่อ) / ปกแก้กี่เล่ม (รายชื่อ) / เล่มไหนหา ASIN จับคู่ไม่ได้ (ถ้ามี) + ลิงก์ฐาน
กฎตาย: ห้ามเรียก/อ้างถึงพร (เลี่ยงไม่ได้ใช้ "พร") | archive เท่านั้นห้ามลบถาวร | แตะเฉพาะ Books Library ใหม่ตัวนี้ | เจอ error รายงาน DM ทันที',
'f',
't',
'{"@once"}',
now()
);
