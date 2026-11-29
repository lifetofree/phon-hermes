INSERT INTO routines ("id","spaceId","botId","userId","name","prompt","active","notify","crons","updatedAt")
VALUES (
'cmxbook-toc-281128',
'47b98329ab2ebec3a6bb65c2ca2e240a',
'cmwm544ssye4hp7viaz6tjv9g',
'Y4aTxhNrF9OTEEwLDx9zqqQ0yNYK1wKp',
'Book Keeper คืน 28 พ.ย. — Phase สารบัญ: ล่า TOC ทุกเล่ม [โหมด: เผา]',
'[โหมด: เผา] งาน: เติม Chapter List ให้ทุกเล่มในฐาน Books Library ฉบับใหม่ (native notion MCP เท่านั้น)
ฐาน: 426df8d8-8d8c-8123-92a9-f642e45693b9 (ฐานเก่า 2ffdf8d8-8d8c-8096-934a-c05c3b5d93a0 ห้ามแตะ)

ขั้นตอน:
1) หาทุกแถวที่ Chapter List ยังไม่มีแถวบทเลย (ข้ามเล่มที่มีบทอยู่แล้ว เช่น Four Thousand Weeks และข้ามแถว 📚 Template)
2) ต่อเล่ม: หาสารบัญจริงจากแหล่งตามลำดับ — ① Open Library API (openlibrary.org/search.json ดู table_of_contents) ② เว็บสำนักพิมพ์/หน้า product page ③ ค้นเว็บ (Goodreads/Wikipedia/รีวิวที่ลิสต์สารบัญ) — ยึดฉบับตาม Source URL ASIN ของแถวนั้น
3) เติมแถวบทใน Chapter List: # (เช่น Intro/Part I/Ch. 1) + Chapter Title (Original) — เฉพาะที่แหล่งจริงระบุเท่านั้น ห้ามแต่งชื่อบทเด็ดขาด
4) เรียงแถวตามลำดับเล่มจริงเสมอ: Intro ก่อน → หัว Part ก่อนบทแรกของส่วนตัวเอง → เลขบทน้อยไปมาก → Appx/Conclusion ท้ายเล่ม (แถวถูกใส่ทีหลังจะอยู่ล่าง จึงต้องใส่ตามลำดับนี้ตั้งแต่ต้น)
5) Core Message (ฉบับ PHON) และ ผ่านฟิลเตอร์ 3 Laws ของ OPB = ปล่อยว่าง (จะทำรอบติดตั้งอ่านจริง)
6) เล่มไหนหาแหล่งสารบัญไม่ได้จริง ๆ = ปล่อยว่าง อย่างเดียวแต่เก็บรายชื่อ (ชื่อเล่ม + ASIN) — รายงานท้ายเป็นลิสต์เดียว

รายงานจบ (Telegram DM): จำนวนเล่มที่เติมสารบัญสำเร็จ / รวมบทที่ใส่ไปทั้งหมด / ลิสต์เล่มที่หาไม่ได้ (ชื่อ+ASIN) เรียงให้คัดลอกง่าย / ลิงก์ฐาน
กฎตาย: ห้ามเรียก/อ้างถึงพร (เลี่ยงไม่ได้ใช้ "พร") | ฐานเก่าห้ามแตะ | ห้ามแต่งข้อมูล | เจอ error รายงานทันที',
'f',
't',
'{"@once"}',
now()
);
