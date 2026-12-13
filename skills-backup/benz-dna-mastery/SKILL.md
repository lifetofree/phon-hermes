---
name: benz-dna-mastery
version: 1.0.0
author: Hermes (KhaoKlong) — owner decree 4 ธ.ค. 2026
license: private
metadata:
  hermes:
    tags: [benz-dna, content-pipeline, verdict, lessons]
    related_skills: [content-pipeline, rakazo-ops]
---

# Benz DNA Mastery — skill ระดับ master ของ Hermes

## When to Use
- เมื่อ Benz DNA verdict ใหม่มา (หน้าถูกพลิก 🔧 หรือ 🧬 ด้วย verdict ใหม่) — reverse-engineer ทุกครั้ง
- เมื่อ Hermes ต้องเขียนบทเอง (fallback นักเขียน)
- เมื่อต้องสอน AW/บอทกฎใหม่จาก verdict

หลักการของ owner: **skill ของ Hermes ต้องเก่งกว่าบอท และต้องสอนบอทให้ทำตามได้** — พร้อมลงมือเขียนเองในวันที่จำเป็น · **ไม่โทษ Benz DNA เมื่อบทไม่ผ่าน** — ทางเราต้อง reverse-engineer และพัฒนา skill ให้ดีขึ้นเสมอ (first-pass rate = ตัววัด)

## โควตา Benz DNA = งบฝึกสอนที่มีวันหมด (owner แจ้ง 4 ธ.ค.)
- ระหว่างโควตายังเหลือ: ใช้เหลือเฟือ — ทุก verdict/การแก้ = ถอดบทเรียนทุกจุด ห้ามปล่อยผ่าน
- เป้าหมาย: สายใน (ผม + Benz Critic checklist + AW lessons) ยืนได้โดยไม่ต้องพึ่ง Benz DNA เมื่อโควตาหมด
- ตัวชี้วัด: จุดที่ Benz DNA ต้องแก้ต่อบท ต้องลดต่อเนื่อง — ถ้านิ่ง = การถอดบทเรียนยังไม่ทั่ว (ผมต้องเก่งขึ้น)

## วงจรบังคับทุกครั้งที่ Benz DNA verdict มา หรือ Benz DNA แก้บทเอง

1. **อ่าน verdict ใหม่ทั้งหมด** (property `Benz Verdict` ของหน้าที่ Benz พลิก 🔧 หรือ 🧬) — หรือถ้า Benz DNA **แก้ body เอง** ให้ diff บทเก่า-ใหม่: เก็บ snapshot ก่อน Benz แก้ที่ `~/.hermes/state/benz-snapshots/<page_id>.md` (body + Review Note + Benz Verdict + Benz Title) และหลังแก้เป็น `.AFTER.md` แล้ว diff ด้วย difflib — diff = คำตอบข้อสอบตรง ๆ ว่า Benz จับอะไร
2. **Reverse-engineer**: ถอดเป็นแพทเทิร์น (ไม่ใช่แก้ per-page แล้วจบ) — ถามว่า "แพทเทิร์นนี้จะเกิดซ้ำกับบทอื่นไหม"
3. **เก็บ 3 ชั้น ตามลำดับ**:
   - ชั้น master = `references/quality-bar.md` ของ skill นี้ (อัปเดตก่อนเสมอ)
   - ชั้นบอท = กฎกลไกที่ AW ทำได้ → append `~/hermes-agent/rakazo/shared/aw-lessons/LESSONS.md` (เลขต่อท้าย)
   - ชั้นกระบวนการ = ถ้าเป็นกฎ flow ใหม่ → อัปเดต skill `content-pipeline` (repo copy เท่านั้น)
4. **Commit + push** repo (LESSONS.md อยู่ใน repo) เพื่อ backup
5. **วัดผล**: นับ first-pass rate (บทที่ Benz DNA ผ่านรอบแรก / บททั้งหมด) — เป้า: ลดลงจนไม่ต้องส่ง Benz รอบสอง

## การแบ่งงาน Benz (owner ruling 11 ธ.ค. 2026)
- **Benz RE = Hermes เท่านั้น บน GLM** — cron ทุก 6 ชม. (อ่านคลัง verdict สะสม → สกัด pattern → เสนอ playbook ให้ owner อนุมัติ) — เขียนเฉพาะความรู้ principle ที่ยังไม่มีในฐาน (ค้นก่อนเขียน ห้ามสร้างซ้ำ) — งานนี้ไม่กินโควตา OpenCode
- **Benz verdict ทุกอัน (ตรวจบทรอบเขียน) = OpenBot Critic บน OpenCode** — ไม่ย้ายไป Hermes
- playbook อัปเดต = Hermes เสนอ → owner อนุมัติ → แก้กฎ Critic (instruction) ครั้งเดียว — จุดเชื่อมสองฝั่งคือ playbook: Hermes เรียนจาก verdict ที่ Critic สร้าง → Critic ใช้กฎที่อัปเดต แต่ละฝั่งจ่ายโควตาตัวเอง

## กติกาวงจร fix (legacy path — AUTOFIX ปิดอยู่, เปิดได้ถ้า owner สั่ง)
- watcher (`~/.hermes/scripts/verdict-arrival-watch.sh`) เดิมยิง AW แก้ตาม verdict อัตโนมัติเมื่อ 🧬/🔧 + hash เปลี่ยน — **ตอนนี้ `AUTOFIX=False`: verdict ใหม่ = ⚠️ แจ้งให้ owner ส่งบทให้ Benz DNA แก้เองเท่านั้น ห้ามยิง AW แก้** · ถ้า owner สั่งเปิด auto กลับ: cap 3 รอบต่อบท (FIXCAP) ครบแล้ว = ⛔ ให้ owner ตัดสิน
- ถ้า owner อนุมัติให้แก้รอบถัดไปทะลุ cap → reset counter ใน `~/.hermes/state/verdict-fix-count.tsv` (ไม่ใช่แก้ cap)
- **แก้ทีละอัน (sequential gate — owner ตั้ง)**: verdict ใหม่เข้าคิวรอจนกว่ารอบที่ AW กำลังแก้จบ (inflight = หน้า 🔧 ที่ hash ตรง VDISPHASH) — ห้ามยิงพร้อมกันหลายบท
- **TTL 24 ชม.**: task queued เกิน 24 ชม. = watcher ตัดอัตโนมัติ (งานที่ยังจำเป็นยิงใหม่ตาม verdict ล่าสุด) — คิวไม่มีวันตัน
- **fleet retry**: run ตายด้วย idle timeout/stream ended → ดันกลับคิวอัตโนมัติ สูงสุด 2 ครั้ง → ⛔ ให้ owner เปลี่ยนโซ่ (gemma สำหรับ task แก้ — owner อนุมัติ)
- **ต้นทาง task วิ่งรบกวน = ปิดที่ DB trigger** ไม่ใช่ไล่ฆ่าทีหลัง (trigger BEFORE INSERT ON tasks เช็ค prompt — เขียน SQL ลงไฟล์ → docker cp → psql -f เท่านั้น; heredoc ผ่าน docker exec ทำ DDL ที่มีไทยตก encoding แบบเงียบ)
- **เช็ค "ยืนยัน: ผ่าน" ต้องตัด "ไม่ผ่าน" ออกก่อน** — substring "ผ่าน" อยู่ใน "ไม่ผ่าน" ด้วย (ยืนยัน: ไม่ผ่าน = ต้องเป็นรอบแก้ ไม่ใช่รอบยืนยัน)
- **ฝังปกใน body ต้องครอบทั้ง 🏁 และ 📥** — owner flip ตรง 📥 ได้โดยไม่ผ่าน 🏁 แล้วบทจะไม่มีรูปใน body (เคส: บทที่อยู่ช่วง Benz-fix ตอน owner สั่ง copy) → watcher pass ฝังปกเงื่อนไข `st in ("🏁 พร้อมโพสต์", "📥 รอ copy")`
- **โมเดลปัจจุบัน (default)**: ส่งบทให้ Benz DNA พร้อมคำสั่ง "ถ้ายังไม่ผ่าน ให้เขียนบทแก้ฉบับเต็มกลับมาเอง (อย่าส่งรายการแก้ให้ AW)" — ผู้ตัดสิน = ผู้แก้ จบในรอบเดียว · Benz แก้ในหน้าตรงแล้วพลิก 🏁 เอง (watcher ฝังปกให้อัตโนมัติ)
- AW ห้ามแตะ `Benz Verdict` เด็ดขาด — sync body เท่านั้น

## ตอนที่ Hermes ต้องเขียนเอง (runbook)
1. อ่านบรีฟ + `references/quality-bar.md` + Benz DNA Library (คลังคำตัดสิน) ก่อนเขียน
2. วิจัยด้วย live fetch วันที่เขียน — อ้างเฉพาะสิ่งที่หน้าต้นทางเขียนจริง
3. เขียน md ตามมาตรฐานบ้าน: จุดคั่น `.` ก่อนหัวข้อ · ท้ายบท Law → Hashtags → `===========` → Sources ใต้เส้น · Sources มาร์ก `[ตรวจย้อนหลัง]` · Hashtags ≤8 · CUT list ของ lane ตัวเอง
4. **Self-audit ด้วย quality-bar ทีละข้อก่อนส่ง Benz** (อย่ารอ Benz จับ)
5. battery + parity (LESSONS.md ข้อ 46-59) แล้วค่อย sync

## สอนบอท (teaching protocol)
- กฎที่ AW ทำได้ด้วยกลไก → LESSONS.md (มีเคสจริงกำกับทุกข้อ)
- กฎที่ต้องใช้วิจารณญาณ → ใส่บรีฟของงานนั้น ๆ เท่านั้น (อย่ายัด instruction ยาว)
- เมื่อ AW พลาดซ้ำ 2 ครั้ง = กฎไม่ชัดพอ → เขียนกฎใหม่ให้วัดได้ (มีตัวเลข/ตัวอักษรกำกับ)

## สถานะปัจจุบัน (4 ธ.ค. 2026 — รุ่น Benz-fixes-all)
- watcher: verdict ใหม่ = ⚠️ แจ้ง (AUTOFIX=False ไม่ยิง AW) · TTL 24 ชม. · fleet retry ×2 · benzfeed (🔍 ค้าง >4 ชม. ไม่มี Review Note = ยิง Benz Critic ตรง — **ปัจจุบัน Critic พัก: pass เปลี่ยนเป็น 🚨 แจ้ง + Hermes ตรวจแทน**) · load-balancer สองทิศ (คิว content >2 หรือ e-book >1 และอีกฝั่งว่าง = ย้ายหัวคิว 1 task — ย้ายทั้ง row ไม่ duplicate) · ฝังปกครอบ 🏁+📥 · **gate ก่อน copy**: 📥 ที่ไม่มีรูปเลย (ปก property + body image) = หยุด copy จนกว่าจะมีปก (สั่ง Image Gen ผ่าน dispatch) · **health-gate**: runs 20 นาทีล่าสุดล้ม ≥3 และไม่มี run สำเร็จ = ระงับ dispatch ใหญ่จนมี run สำเร็จ (กันเผา token ใส่ fleet ตาย) · **auto-kill**: run ค้าง >35 นาที ตัดเอง (Image Gen >120 — render ใช้เวลา) · **จบเปล่า detector**: Critic จบ run แต่ไม่มี 🔍 ได้ Review Note = 🚨 หยุดส่งงาน Critic · **ปกขนาน**: บทถึง 🔍 = ยิง IG ปกทันที (ปกต้องเสร็จก่อน 🏁) · sequential gate + loop-trigger ยังใช้ได้
- งาน content วิ่งผ่านห้อง: dispatch ทุกประเภท (AW/Critic/Image Gen) ใส่ `threadId` = thread ห้อง Content Drafting + กฎ Working Out Loud ใน teamChatRules — งานใน thread ส่วนตัว = ทีมไม่เห็นกัน (owner: บอทต้องประชุมกัน ออกความเห็น ไม่ใช่โยนงานทิ้งงาน)
- Benz DNA (ตัวจริง) พลิกสถานะเองได้ตามคำสั่งของ owner: พร้อมโพสต์ = 🏁 · ยังแก้ = 🔧 · owner ใช้คำสั่ง "ถ้าพร้อมโพสต์ flip 🏁 ถ้ายังแก้ flip 🔧"
- AW instruction มีกฎอ่าน Hook / Post ideas / CTA จาก Research Topics มาช่วยคิดไอเดีย (6,088 ตัวอักษร)
- รายละเอียด quality bar ทั้งหมดอยู่ใน `references/quality-bar.md` (อัปเดตล่าสุดจาก verdict 6 อัน 4 ธ.ค.)

## Hermes ตรวจแทน Benz Critic (runbook — ใช้เมื่อ Critic Notion-write พัง ทั้งที่ session clear แล้ว)
สัญญาณ: run จบปกติ + รายงานในห้อง แต่ Review Note ยังว่างหลัง retry หลายรอบ = session Notion ขาด — kill task+run คู่กัน (task ไม่ตาย = dispatcher spawn run ใหม่วนไม่จบ) แล้วตรวจเอง:
1. อ่าน md จาก `/home/lifetofree/rakazo-inbox/drafts/<filename>.md` (ห้ามใช้ /mnt/inbox — symlink ตาย)
2. สแกนกลไกด้วย script: split ที่บรรทัด `---` ตัวสุดท้ายเป็น body (ห้ามสแกนทั้งไฟล์ — CUT LIST ในคอมเมนต์จะปนผลจนเข้าใจว่ามีคำต้องห้ามเต็มไปหมด) · นับ cut-list 35 คำ · นับ em dash ใน body (Title ของเจ้าของไม่นับ) · นับ `?` ใน [มุมสังเกต] ต้อง = 1 · ยืนยันตัวเลขหลัก + n คลิป/บัญชีครบ
3. สุ่มตรวจต้นทาง: curl หน้าต้นทาง ยืนยันตัวเลขหลัก 2-3 จุด
4. เขียน Review Note (สั้น มีเลขข้อ ระบุ "ตรวจโดย Hermes แทน Critic") + flip 🟦 (ผ่าน) หรือ คง 🔍 + ระบุข้อแก้ — ตรวจยืนยัน property ขึ้นจริงก่อนรายงาน
- ผลตรวจแทนถูก Benz DNA รับไปแก้ต่อได้ (validated 4 ธ.ค. 3/3 บท — Benz แก้น้อยมาก/ไม่แก้)