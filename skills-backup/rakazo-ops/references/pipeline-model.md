# โมเดล pipeline ปัจจุบัน — Benz DNA แก้เอง + นักเขียน 2 สาย (owner อนุมัติ)

## สถาปัตยกรรม
- **Benz DNA ตัวจริง = ตรวจ + แก้เองในหน้า + พลิก 🏁** — watcher `AUTOFIX=False` (verdict ใหม่ = ⚠️ แจ้งให้ owner ส่งงาน Benz เท่านั้น ห้ามยิง AW แก้) — AW = เขียนอย่างเดียวจบ 1 ครั้ง (ฝั่ง Benz: skill benz-dna-mastery)
- **AW-2 `Adduck Writer E-book` (id cmxaw2ebc90a87109895, สี #7A5CFF)** = งานหลัก e-book chapter + สำรอง content; instruction = กติกาแบ่งงาน + instruction AW ฉบับเต็ม; รับ content ได้เมื่อ broker ย้ายให้เท่านั้น ห้ามหยิบเอง
- ทางเข้า flow: owner เลือกหัวข้อใน Research Topics DB `427df8d8-8d8c-815e-98d1-e2f3f0bfb8df` (สถานะ "รอเลือก" = วัตถุดิบ) → watcher loop-trigger ยิง AW → 🔍 Benz Critic → 🟦 → owner ส่ง Benz DNA → Benz แก้/พลิก 🏁 → watcher ฝังปก → 📥 → copy → publish → ✅

## กันบอทแย่งงาน (owner: "วางให้ดี ๆ อย่าให้แย่งงานกันเอง")
1. งาน 1 ชิ้น = ผู้ทำเดียว — ย้ายงาน = UPDATE `tasks.botId` ทั้ง row เท่านั้น ห้าม duplicate เป็น task คู่
2. AW-2 รับ content เมื่อ: คิว AW queued >2 และ AW-2 ไม่มี queued/running (watcher pass 13 ย้ายหัวคิว ทีละ 1)
3. มาตรฐานชุดเดียว: LESSONS.md ไฟล์เดียวกัน + sync instruction ทั้งคู่ทุกครั้งที่แก้
4. Benz Critic ตรวจแบบเดียวโดยไม่สนใครเขียน

## DB gotchas (bots/tasks/runs)
- `bots.userId` NOT NULL — INSERT บอทใหม่ต้องใส่ (ไม่ใส่ = null constraint error)
- dispatcher วิ่ง **serial ต่อบอท** ไม่มี config ขนาน — scale = เพิ่มจำนวนบอท
- `bots` ใช้ `modelProvider`/`modelId`/`modelCredentialId` (AW/AW-2 ว่าง = default fleet) · ชื่อคอลัมน์ camelCase (`archivedAt`)
- `runs` ไม่มี `summary`/`finishedAt` · `tasks` ไม่มี `error` (ดู error จาก runs."error")
- bump `tasks.updatedAt` อย่างเดียวไม่กระตุ้น retry — task ที่ failed แล้ว dispatcher ไม่หยิบซ้ำ ต้อง INSERT routine @once ใหม่

## เคลียร์ค้าง / กู้คิว
- เคลียร์งานค้างทุกบอทเมื่อ owner สั่ง reset: `UPDATE tasks SET status='failed' WHERE status IN ('queued','running')` + `UPDATE runs SET status='failed' WHERE status='running'`
- run ค้าง running >30 นาที = ดับ (UPDATE status='failed' + เขียนสาเหตุใน "error")
- Benz Critic run timeout วนซ้ำ = สัญญาณโควตาโมเดล upstream หมด — รอ owner reset โควตาแล้วยิง routine @once ใหม่
- ยิงตรงให้บอททำงานทันที: INSERT routines (crons `@once`, nextRunAt = now) → dispatcher สร้าง task เองภายใน ~นาทีเดียว