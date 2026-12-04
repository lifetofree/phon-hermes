# Flow v2 Proposal — แก้ระบบให้ไม่รั่วซ้ำ (เสนอ 5 ธ.ค. 2026 เช้า)

> จากวันที่ 4 ธ.ค.: token ทุกเจ้าหมด · งานจริงที่ผลิต = 3 บท (Benz DNA ตัวจริงแก้) + ปก · fleet ล้ม 101 runs (72%) · MiniMax เต็ม 2 รอบ · GLM (Hermes) เต็ม 1 รอบ

## 1. ต้นตอที่วิเคราะห์ได้ (4 รูรั่ว — พร้อมหลักฐาน)

| # | รูรั่ว | หลักฐาน | ตัวดักที่ live แล้วคืนนี้ |
|---|---|---|---|
| 1 | **จบเปล่า**: bot จบ run แต่เขียน Notion ไม่สำเร็จ (Critic session พัง) — เผาเต็ม prompt ได้ 0 | Critic วิ่ง 6+ รอบ ไม่มีหน้าไหนถูกเขียน | pass 15 จบเปล่า detector 🚨 |
| 2 | **Zombie ซ้ำรอบ**: clear session/run แล้ว task เดิมวน spawn ใหม่ = งานเดิมทำ 2-3 รอบขนาน | AW 21:05 + 21:20 วิ่งคู่ · Critic 22:05+22:10+22:25 วิ่งคู่ | auto-kill 35 นาที + kill task+run พร้อมกัน |
| 3 | **Retry storm ใส่ระบบตาย**: ล้ม ≥3/20 นาทียังยิงต่อ — ทุกล้มจ่าย prompt เต็มบน MiniMax (หัวโซ่) | 101 ล้ม วันนี้ (AW ล้ม 63/71) | pass 6.5 health-gate 🚑 (แก้บั๊กคั่น `|` แล้ว) |
| 4 | **Chief reactive สร้างงานจากงาน**: ทุก board edit → notification → task ใหม่ → dispatch ลงลึก (IG/AW/Scout งอก 7 ตัวใน 10 นาที) | Chief queued ×5 ช่วง Benz แก้บอร์ด 22:1x-22:4x | ปิด feeder ตรวจ 4 ชม. แล้ว + Chief กฎห้ามยิง Critic |

## 2. Flow v2 — โครงสร้างเดินจริงตั้งแต่คืนนี้

```
09:00 Chief: Research Topics → เลือกแล้ว → dispatch AW (feeder เดียวของ stage เขียน)
      └─ พร้อม dispatch IG ปกขนาน (pass 14 — ปกเสร็จก่อนบทเสมอ)
AW เขียน (auto-kill 35 นาที · health-gate กันยิงใส่ระบบตาย)
🔍 ตรวจ = 2 สายอัตโนมัติ:
      สายปกติ: Benz Critic (เมื่อ probe Notion-write ผ่าน)
      สายสำรอง: ถ้า Critic "จบเปล่า" (pass 15 🚨) → Hermes ตรวจแทน + แจ้ง owner
🟦 พรส่ง Benz DNA (จุดตัดสินของพร — template เดิม)
Benz DNA แก้ในหน้า + 🏁 + Benz Title (สายข้อความ — ไม่มีรูป ตามสายแยก)
🏁 watcher: ฝังปก (มาจากสาย IG ขนาน) + AltText EN
📥 พร flip → watcher copy → พร publish → ✅
```

**หลักการ 5 ข้อที่ทำให้ไม่ซ้ำซ้อน:**
1. **หนึ่ง stage = หนึ่ง feeder** — ตรวจมี feeder เดียว (watcher มี health-gate + จบเปล่า detector); เขียนมี feeder เดียว (Chief 09:00); ปกมี feeder เดียว (pass 14)
2. **จบต้องมีของ** — run จบ = ต้องเปลี่ยนบางอย่างบนหน้า ไม่งั้น = จบเปล่า = 🚨 + bypass อัตโนมัติ
3. **task ตาย = run ตายด้วย** — kill ต้องแล่นทั้ง 2 ชั้น กัน zombie วน spawn
4. **สายแยกชัด**: ข้อความ = Benz DNA / รูป = Image Gen (หรือ Hermes render ตรงเมื่อ fleet สั่น + อนุมัติ) / ตรวจ = Critic หรือ Hermes
5. **ผู้จัดคิวต้องเช็คสถานะก่อนยิง** — Chief ห้าม dispatch งานที่ปลายทางเสร็จแล้ว (มี state-check ใน proposal ด้านล่าง)

## 3. Scheduler หลังเก็บกวาดคืนนี้ (เหลือ active 4 — ทุกตัวจำเป็น)

| บอท | routine | cron | หน้าที่ |
|---|---|---|---|
| Chief | Research Topics → AW | 09:00 รายวัน | feeder งานเขียน |
| Chief | Inbox no-status → Archive | 09:00 รายวัน | เก็บกวาดหน้าไร้สถานะ |
| Chief | รวมรายงานทีม → daily-report | 21:00 รายวัน | สรุปประจำวัน |
| Scout | Research Topics เคลียร์ตัด | 09:00 รายวัน | เคลียร์หัวข้อที่ใช้แล้ว |

ปิดแล้ว: ~~Chief ตรวจ draft ทุก 4 ชม.~~ (feeder ซ้ำของ watcher — ต้นตอ re-audit zombie) · ลบ @once เก่า 6 ตัว

## 4. Watcher passes (17 ตัว — ดักครบทุกจุดที่เคยติด)

TTL/rescue · meta-fill · 📥 copy gate (ตรวจรูปก่อน copy) · 🏁 cover-embed · loop-trigger · 🚑 health-gate · 🔪 auto-kill 35/120 · loop-kill · benz feed · balancer สองทิศ · **จบเปล่า detector (ใหม่)** · **ปกขนานอัตโนมัติ (ใหม่)**

## 5. สิ่งที่ต้องตัดสินใจ (ให้พรตอบเช้านี้)

1. **Critic กลับมาเมื่อไหร่**: พรแก้ Notion connection ระดับแอป (reconnect) → ผม probe เขียนทดสอบ → ผ่าน = กลับมาใช้, ไม่ผ่าน = Hermes ตรวจแทนต่อ (ต้นทุน = โควตา GLM ผม)
2. **Hermes render ปกตรงเมื่อ fleet สั่น**: อนุมัติเป็นนโยบายถาวร? (คืนนี้ทำแล้ว — render 3 ใบ 3 นาที ไม่เผา fleet เลย; แต่ identity ยังเพี้ยนเล็กน้อย เพราะไม่มี LoRA มาสคอต — IG ยัง render ตรงกว่าเมื่อ fleet ปกติ)
3. **โควตา alert**: ให้ผมแจ้งพรทันทีที่ fail rate > 50% ใน 1 ชม. (ก่อน quota ตาย ไม่ใช่หลัง) — ตกลง threshold ไหม

## 6. เป้าที่วัดได้ (สัปดาห์หน้า)

- fail rate: 72% → **< 15%**
- token ต่อบทที่ publish จริง: ลด ~3-4 เท่า (หลังปิด 4 รูรั่ว)
- Critic catch rate: Benz ต้องแก้ ≤ 3 จุด/บท (baseline 18/6 บท) — ไม่ลด = ผมสอนไม่ทั่ว
- บทจบวงจรเต็มสายโดยไม่ต้องมีใครตามแก้มือ: ≥ 90% ของบท

## 7. สิ่งที่ทำแล้วคืนนี้ (สรุปสั้น)

- scheduler: ปิด feeder ซ้ำ · ลบ @once เก่า 6 · เหลือ active 4 ที่จำเป็น
- watcher: +จบเปล่า detector · +ปกขนาน · auto-kill 60→35 นาที · health-gate แก้บั๊ก
- Chief: แก้กฎขัดแย้ง (ห้ามยิง Critic ระหว่างพัก) · ห้องรายงานแยกชัด (content → Content Drafting)
- 3 บทใหม่: Benz DNA แก้ครบ + ปก render ตรง (ไม่เผา fleet) + AltText EN + 📥 copy ลง Adduckivity ครบ — **พร้อม publish เช้านี้**
- Benz Critic: พัก + กัน respawn ทุกชั้น (task/run/routine) — รอ connection fix
