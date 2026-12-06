# Model fuel & run ops — 9router tiers, rakazo role choices, dispatch + run states

## สถาปัตยกรรมเชื้อเพลิง (ที่ตั้งไว้และเหตุผล)

- **GLM (z.ai) = ของ Hermes คนเดียว** — ห้ามใส่ในโซ่ฟลีตทุกกรณี (owner เก็บโควตาไว้ให้ agent ส่วนตัว)
- **luna (zen/gpt-5.6-luna) = role `approval` เท่านั้น** — ห้ามเป็น main ของ Benz Critic/บอทอื่น; approval backup รอง = kimi
- โซ่ main: fleet-chain/fleet-mid/fleet-quality ใน 9router = MiniMax นำ → kimi → (luna เฉพาะ fleet-quality) → **gemma ปิดท้ายเสมอ (ปลอดภัยสุด)**
- เหตุผลลำดับ: MiniMax ไม่เตือนโควตา Go; zen (OpenCode Go) มี 5-hour/weekly window — เอาไว้เป็น backup เท่านั้น

## แก้ tier ใน 9router (ช่องทางที่ใช้ได้จริง)

```bash
python3 - <<'EOF'  # combos อยู่ ~/.9router/db/data.sqlite (plaintext JSON)
import sqlite3, json
con = sqlite3.connect("/home/lifetofree/.9router/db/data.sqlite")
cur = con.cursor()
cur.execute("UPDATE combos SET models = ?, \"updatedAt\" = datetime('now') WHERE id = ?",
            (json.dumps(["minimax-api/MiniMax-M3.1-Flash", "zen/kimi-k3.1-pro",
             "local-gemma//home/lifetofree/models/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf"]), "<combo_id>")
con.commit()
EOF
docker restart 9router   # ไม่ต้อง restart — 9router อ่าน combos สดจาก SQLite ต่อ request (ยืนยันแล้ว: probe เปลี่ยนหัวโซ่ทันทีหลัง UPDATE); restart = approval-gated action ในกะดึก
```
- probe หลัง restart: POST `http://127.0.0.1:20128/v1/chat/completions` ด้วย key จาก `apiKeys` + `"model": "fleet-chain"` — field `model` ในคำตอบบอกว่าโซ่เลือกตัวไหน
- fallback ทำงานระดับ combo ใน 9router: ตัวแรก stall/402 → ตัวถัดไปอัตโนมัติ

## แก้ role ฝั่ง rakazo app (fallback ของ app เอง)

- ตาราง `user_model_role_choices`: role ∈ `main`/`approval`/`computer` (enum จริงอยู่ `/app/packages/contracts/src/models/model-roles.ts` ใน container rakazo-api) · position = ลำดับ · `credentialId` = credential ที่ใช้ยิง · provider = `openai-compatible`
- app อ่านสดจาก DB ต่อ call — แก้แล้วใช้ได้เลย ไม่ต้อง restart
- owner แก้ค่าเดียวกันนี้ผ่าน console ได้ (ตารางเดียวกัน) — ก่อนแก้ SELECT ดูก่อนเสมอว่า owner ตั้งอะไรไว้แล้ว อย่าทับของ owner โดยไม่จำเป็น
- credential ที่ baseUrl ชี้มาที่ 9router ต้องใช้ **9router API key เท่านั้น** (ตาราง apiKeys ใน sqlite 9router — Default / rakazo-fleet / rakazo-fleet-v2 ไม่มี restriction) — ใส่ key ของ provider อื่น = 401 `API key required for remote API access`
- บอทที่ pin โมเดล (`bots.modelProvider`+`modelId`) resolve credential ตาม label — pin ชื่อที่ credential key เสีย = บอทนั้นตายเฉพาะตัวตลอดช่วงนั้น (เคส IG pin fleet-quality) แม้แก้ role rows แล้วก็ตาม; แก้ = `UPDATE bots SET "modelId"='<label ที่ credential key ถูก>' WHERE name=…` แล้วยิง run ใหม่ probe ยืนยัน

## วินิจฉัย run ตาย — ไล่ตามลำดับนี้

1. อ่าน `runs.error` (JSON): `primaryError` = สาเหตุตัวนำ, `backups[]` = ตัวรองที่ลองแล้ว — **401 ใน backups = credential key เสีย ไม่ใช่ quota**; timeout/stall = โมเดลต้นทางหน่วง
2. `docker logs 9router` หาบรรทัด `[COMBO]` — โชว์ว่าลองโมเดลไหน succeeded/failed พร้อมจำนวน messages/tools (บรรทัด payload ใหญ่ = run จริงของบอทกำลังวิ่งอยู่)
3. quota window: OpenCode Go มี 5-hour/weekly window — เต็มแล้วอาการคือ stream stall/idle timeout แยกจาก 401 — เช็คหน้า Limits ก่อนไล่หา bug
4. probe combo ตรง (stream:false) เทียบกับอาการของ app (stream:true) ก่อนสรุปว่าเชื้อตายทั้งโซ่
5. ฟลีตตายกระจาย timeout ทั้งหมด + โซ่มี gemma local = สงสัย llama-server prefill saturation ก่อนเสมอ (bot prompt 10-20k tok = prefill หลายนาที, app timeout ตัดก่อนจบ, retry ยิ่งอัดคิว) — ยืนยันและระบายดู skill local-llm-serving §7

## run states + กลไก dispatch

- `runs.status`: `running` / `waiting_input` / `completed` / `failed` · **ไม่มีคอลัมน์ endedAt/endReason** — ใช้ `completedAt` · app ไม่ auto-retry @once task ที่ fail — ต้องยิงซ้ำเอง
- **waiting_input มี 2 ความหมาย** ตรวจก่อนตัดสินใจ: (a) stream กำลังวิ่งยาว (log 9router มี COMBO succeeded ไล่ต่อเนื่อง = ปกติ อย่าแตะ) (b) บอทถามคำถามรอคำตอบ — เช็คข้อความล่าสุดใน thread: block `{"kind":"ask","status":"pending"}` = ถามจริง (blocks เข้ารหัส อ่านจาก DB ตรงไม่ได้ ต้องดูใน app UI)
- dispatch ช่องทางที่พิสูจน์แล้ว = INSERT @once routine ตรงเข้า DB: ตาราง `routines` (crons `{"@once"}`, `nextRunAt`=now, spaceId/botId/userId ตาม `scripts/rakazo-dispatch-watcher.py`) — run เริ่มใน ~1 นาที; ไฟล์ผ่าน `shared/dispatch-requests` = ทาง watcher (ช้ากว่า อ่านเป็นรอบ)
- **ก่อน dispatch AW แก้หน้า Benz review ใด ๆ ให้ SELECT task ล่าสุดของ AW ก่อนเสมอ** — Chief มีระบบกันวงจรค้างที่ auto-dispatch AW แก้หน้าที่ติดลูป AW↔Benz เอง (task ขึ้นต้น "ระบบตรวจพบวงจร AW↔Benz ค้าง") — ยิงซ้ำ = เปลืองโควตา + สอง run แก้หน้าเดียวกันทับกัน
- **run กลางคืน/งานที่ไม่มีคนคุม: บังคับ no-ask** — เติมท้าย prompt "ห้ามถามคำถามรอคำตอบ ถ้าไม่ชัดให้ตัดสินใจเองตาม task/LESSONS แล้วรายงานท้ายงาน" — บอทถามแล้ว run ค้าง waiting_input ไม่มีใครตอบ
- เกณฑ์ซอมบี้: run อายุเกิน ~1 ชม. ที่ยังไม่ทิ้ง artifact ใด ๆ (หน้าที่ควรแก้ last_edited ไม่ขยับ) ทั้งที่ run รุ่นเดียวกันเสร็จหมดแล้ว = stream ตายเงียบ — ยกเลิกแล้วยิง @once ใหม่ อย่ารอต่อ
- ยกเลิก run ค้าง: `UPDATE runs SET status='failed', error='เหตุผล', "completedAt"=now(), "leaseOwner"=NULL, "leaseExpiresAt"=now(), "updatedAt"=now() WHERE status='waiting_input' AND "botId"=...`
- watcher ที่นับเฉพาะ `status='running'` จะตบมือ ALL SETTLED ตอน stream ยาวยังวิ่งอยู่ — นับ `running` **และ** `waiting_input` เป็น active เสมอ
- Benz Critic: completed ไม่ได้แปลว่ามี artifact — ต้องระบุใน task ว่าให้เขียนไฟล์ critique (ชื่อไฟล์ + โฟลเดอร์) หรือรายงาน verdict เต็มในแชท ไม่งั้นรอบตรวจจับหาย · critique ที่ได้โครงตายตัว: GRADE + รายการ F/N ที่ต้องแก้ + ท้ายไฟล์มี "คำรับ paste-ready" สำหรับ field Benz Verdict และขั้นถัดไปคือวงจร re-audit: AW แก้ตาม F/N ครบ → รายงาน md5 ใหม่ + ขนาดไฟล์ + จำนวนบล็อก → ยิง Benz Critic r2 re-audit ทันที (baseline ใหม่ = md5 หลังแก้)
- IG: autopilot อาจไม่คลุมสถานะ 🟦 Ready — งานปกหน้า Ready ให้ reuse prompt จาก routine รอบก่อน (SELECT prompt จาก routines ชื่อเดิม) แล้ว INSERT @once ใหม่ · และบังคับ deliverable ใน task เสมอ: ไฟล์จริงบนดิสก์ (ระบุ path ในรายงาน) + อัปเดต Notion `Cover Image File`/`Alt Text (EN)` + read back ยืนยันว่าค่าขึ้น — IG เคย completed ทั้ง run โดยไม่มีไฟล์ใหม่และไม่แตะ Notion

- query runs ล่าสุดใส่ `"startedAt" IS NOT NULL` เสมอ — Postgres DESC sort = NULLS FIRST run เก่าที่ไม่เคย start (record ย้อนหลายวัน) จะโผล่ทับ run จริง ทำให้เข้าใจผิดว่ามีคนแตะระบบตอนนี้

## เคสแปลกที่เจอซ้ำ

- probe ตรงผ่านหมดทั้งที่ app ตาย → ดูว่า app ตายจาก backup 401 หรือ stream ยาวโดน idle timeout ไม่ใช่เชื้อตายทั้งโซ่
- quota window เต็มของ zen ทำให้ "โมเดลล่ม" ชั่วคราวทั้งซีรีส์ — รอ window รีเซ็ตแล้วโซ่กลับมาเอง อย่ารีบจัดโครงใหม่ทั้งระบบตอนนั้น

## วงจรรับ Benz DNA verdict (ทำครบทุกครั้งที่ owner แจ้งว่า verdict มาแล้ว)

1. อ่าน property `Benz Verdict` + body ของหน้า — แยก 3 กลุ่ม: ต้องแก้ / ควรปรับ / เก็บไว้ (จุดแข็ง)
2. ถอดบทเรียนที่ยังไม่มีใน `~/hermes-agent/rakazo/shared/aw-lessons/LESSONS.md` → append section `จาก Benz DNA verdict ตัวจริง — <slug>` เลขข้อต่อท้ายไฟล์ แต่ละข้อ = กฎ imperative + ตัวอย่างผิดจริงจาก verdict เสมอ แล้ว commit+push (LESSONS.md คือ canon ฝั่ง AW — อย่าเขียนซ้ำใน skill)
3. ยิง AW แก้ตามรายการ "ต้องแก้" ความต้นฉบับทุกข้อ (quote มาทั้งข้อ) + รวม property ที่ติดคำผิดเดียวกัน (Excerpt มักเพี้ยนพร้อม body) + แนบ no-ask clause
4. AW รายงานแล้ว → **ตรวจทุกข้อกับหน้าจริงเอง** (body + properties) ก่อน flip ห้ามเชื่อรายงาน — แล้ว flip Status → 🟦 Ready
5. ระวัง: AW ตั้ง Status = 🔍 Benz review หลังแก้ทุกครั้ง — flip Ready ที่ทำก่อน AW sync รอบสุดท้ายจะโดนดันกลับ เช็คสถานะซ้ำหลัง AW run จบแล้ว re-flip
6. หลัง flip: หน้าที่ผ่านแล้วยังต้องมีปก — งานปกเรียก IG ตามวิธีในหัวข้อ IG ด้านบน
7. ฟลีตเขียนไม่ได้ทั้งคืน (เชื้อเหลือ gemma + timeout ทุก run): แก้ verdict เองตรงใน Notion ได้ — ข้อความที่ Benz สั่ง "ตรวจกับบทความจริงหรือตัด" ต้อง fetch บทความจริงมาเทียบก่อน (เจอจริง = เก็บ + จด quote เป็นหลักฐาน), แก้แบบ PATCH ทีละ block, QC ด้วย grep checklist ครบทุกข้อ (รวม Excerpt/ชื่อหน้า/em dash) แล้ว flip 🟦 Ready — และระบุในรายงานว่าชิ้นนี้ไม่ผ่านมือบอท · แทรก bullet ใหม่กลาง Sources ตามลำดับ = POST children พร้อม `"after": "<block_id>"` (POST ปกติไม่มี after = ต่อท้ายหน้าเสมอ)
