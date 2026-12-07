# รายงาน Audit Performance — wp.adduckivity.com

**วันที่ตรวจ:** 29 พ.ย. 2026 · **เครื่องมือ:** วัดจริงด้วย curl + Chromium (CDP) จาก PHON-SERVER
**สภาพแวดล้อมพบ:** WordPress.com hosting (a8c) + Cloudflare edge, theme twentytwentyfive, Jetpack

---

## 1) สรุปผู้บริหาร

ภาพรวม **ดีมากในระดับ front-end** — โหลดเร็ว (1.3 วิ), request น้อย (12), ไม่มี console error, DOM เล็ก
จุดอ่อนจริงมี 2 เรื่อง: **origin ช้ามากเมื่อ edge cache หมดอายุ (TTFB 6.7 วิ)** และ **รูปโลโก้ PNG 320KB**

| สถิติที่วัดได้ | ค่า | ประเมิน |
|---|---|---|
| TTFB (edge cache HIT) | 0.15–0.21 วิ | ✅ ดีเยี่ยม |
| TTFB (cache MISS / origin) | **6.7 วิ** (ครั้งแรก), 1.4 วิ (ครั้งถัดไป) | 🔴 แย่มาก |
| เวลาโหลดเต็ม (full load) | 1.35 วิ | ✅ ดี |
| จำนวน request | 12 | ✅ น้อยมาก |
| น้ำหนักหน้ารวม | 475 KB (รูป 464 KB) | ⚠️ โดนรูปเดียวถ่วง |
| HTML ขนาด decode | 320 KB (ส่งจริง brotli 40 KB) | ⚠️ ใหญ่ไปนิด |
| DOM nodes | 249 | ✅ เบามาก |
| Console errors | 0 | ✅ สะอาด |
| HTTP/2 + HSTS + brotli | ครบ | ✅ |

---

## 2) ตารางปัญหาที่ต้องแก้ (เรียงตามความรุนแรง)

| # | ปัญหา | หลักฐานที่วัดได้ | ผลกระทบ | รุนแรง | วิธีแก้ |
|---|---|---|---|---|---|
| 1 | **Origin ช้าเมื่อ edge cache หมดอายุ** — HTML cache TTL แค่ 300 วิ (must-revalidate) แต่ origin ตอบ 6.7 วิ | `?nocache=` → TTFB 6.68s / total 7.03s (ครั้งแรก) | ผู้เข้าชมทุก ~5 นาทีที่ cache หมด = เจอหน้าขาว 6-7 วิ ก่อนเนื้อหา | 🔴 Critical | เพิ่ม edge cache TTL (Cache Rules: Cache Everything + Edge TTL 1-4 ชม. สำหรับ HTML) หรือเปิด WP.com edge cache ระดับสูงสุดของ plan + ยืนยัน purge ตอน publish |
| 2 | **โลโก้ hero เป็น PNG 320KB** — แสดงจริงแค่ 280×280px แต่เสิร์ฟไฟล์ 560×560 PNG | `cropped-The-Unbreakable-Duck-OS-logo-1.png?fit=560` = 320KB (67% ของน้ำหนักรูปทั้งหน้า) | รูปนี้คือ LCP element — ผลักเวลา content หลักให้ช้าลง โดยเฉพาะมือถือ | 🟠 High | อัปโหลดเวอร์ชัน WebP ขนาดพอดี (≤560px) → เหลือ ~15-25KB (ลด ~300KB = น้ำหนักรูปหน้าแรก -63%) |
| 3 | **User enumeration เปิดอยู่** — `/wp-json/wp/v2/users` ตอบ 200 | HTTP 200 พร้อมรายชื่อ user | bot เก็บชื่อ user ยิง brute-force + ยิงถี่ = กิน origin (โยงกับข้อ 1) | 🟡 Medium | ปิด REST users สำหรับผู้ไม่ล็อกอิน (WP.com: ใช้ plugin security เช่น Wordfence หรือ code snippet filter `rest_endpoints`) |
| 4 | **รูปปกบทความ oversized** — เสิร์ฟ 1024px แต่จอแสดง 351px (เกิน 3 เท่า) | `?resize=1024` render 351×351 (รูป .webp หลายรูป) | โหลดเกินจำเป็น ~2-3 เท่าต่อรูป (แม้เป็น webp ก็ยังฟุ่มเฟือย) | 🟢 Low | ตั้งความกว้างรูปปกในธีม/ตัวเลือก media ให้เสิร์ฟ 527px+retina หรือพึ่ง srcset ที่เต็มที่ |
| 5 | **readme.html / license.txt เข้าถึงได้** (200) | HTTP 200 ทั้งสองไฟล์ | เปิดเผยข้อมูลเวอร์ชัน — เป็นเรื่องความปลอดภัยมากกว่า perf | 🟢 Low | บล็อกผ่าน Cloudflare WAF rule (path ตรง) — ฟรี ตั้ง 1 นาทีเสร็จ |

**เช็คแล้วปลอดภัยแล้ว (ไม่ต้องแก้):** xmlrpc.php ถูก rate-limit (429) ✓ · debug.log ปิด (403) ✓ · lazy loading รูปปกทำงาน ✓ · ไม่พบ plugin หนัก ๆ นอกจาก Jetpack ที่จำเป็นของ WP.com

---

## 3) ผลคาดการณ์ถ้าแก้ครบ

| สถานการณ์ | ก่อนแก้ | หลังแก้ |
|---|---|---|
| ผู้ใช้ใหม่ (cache หมด) เห็นเนื้อหาหลัก | ~7 วิ | <1 วิ |
| น้ำหนักรูปหน้าแรก | 464 KB | ~165 KB (-64%) |
| น้ำหนักหน้ารวม | 475 KB | ~176 KB |
| พื้นที่โจมตี enumeration | เปิด | ปิด |

---

## 4) ลำดับการแก้ที่แนะนำ

1. **แก้โลโก้ (ข้อ 2)** — เร็วสุด ผลชัดสุด: เตรียม WebP 280/560px แล้วอัปเดตในหน้า editor (10 นาที)
2. **ปรับ cache rule (ข้อ 1)** — Cloudflare Cache Rule หรือ WP.com edge cache ให้ HTML อยู่นานขึ้น (15 นาที)
3. **ปิด users REST (ข้อ 3)** + บล็อก readme (ข้อ 5) — ทำพร้อมกันผ่าน plugin/Cloudflare (15 นาที)
4. ข้อ 4 ค่อยทำตอนปรับธีมรอบหน้า

*รายงานฉบับนี้วัดจากภายนอก (PHON-SERVER → Cloudflare BKK edge) ณ 29 พ.ย. 2026 ~21:00 GMT+7 · ค่าตัวเลข origin อาจแกว่งตามโหลดจริง*
