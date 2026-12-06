# Task & Queue Ops — คิวงาน AW/watcher (จากเหตุการณ์คิวตันซ้ำ)

## ก่อนทำอะไรกับ tasks — รู้ว่า prompt ถูก seal
- `tasks.prompt` ใน DB = **sealed hash** (`rkz1:<id>:<hash>`) อ่านเนื้อหาไม่ได้ — ห้าม filter/join ด้วยเนื้อหา prompt ให้ filter ด้วย `"createdAt"` window + `"botId"` + status แทน (เวอร์ชันอ่านได้ = `routines.prompt`)

## คิวตัน: ต้นตอ + กลไกกัน (3 ชั้น)
1. **TTL**: task queued เกิน 24 ชม. = failed อัตโนมัติ (watcher pass 9) — run ที่ตายทิ้ง task ไว้ queued ตลอด คิวจะตันถ้าไม่มี pass นี้
2. **fleet retry**: run failed ด้วย `idle timeout` / `Stream ended` / `modelFallback` → re-stamp task `"createdAt"=now()` (ดันขึ้นหน้าคิว) สูงสุด 2 ครั้ง → ตัวที่ 3 = failed + แจ้ง owner เปลี่ยนโซ่ (watcher pass 10, state: `~/.hermes/state/verdict-retry.tsv`)
3. **ต้นทางวิ่งรบกวน (task spam จาก client/session เก่า) = ปิดด้วย DB trigger ไม่ใช่ไล่ฆ่า**:
   ```sql
   CREATE OR REPLACE FUNCTION block_loop_tasks() RETURNS trigger AS $$
   BEGIN
     IF NEW.prompt ILIKE '%<pattern>%' THEN
       RAISE EXCEPTION 'blocked (owner <date>)';
     END IF;
     RETURN NEW;
   END;
   $$ LANGUAGE plpgsql;
   CREATE TRIGGER trg_block_loop BEFORE INSERT ON tasks
   FOR EACH ROW EXECUTE FUNCTION block_loop_tasks();
   ```
   ผูกไว้ตรวจสอบด้วย INSERT ทดสอบจริง (trigger เงียบ = DDL ไม่ได้สร้าง)

## Dispatch sequential gate (legacy — ปิดอยู่ AUTOFIX=False)
- โมเดลปัจจุบัน = Benz-fixes-all: verdict ใหม่ = watcher ⚠️ แจ้งให้ owner ส่งบทให้ Benz DNA แก้เองในหน้าแล้วพลิก 🏁 — watcher ไม่ยิง AW แก้อีก (การสอนย้อนกลับ = diff บทเก่า-ใหม่ ดู skill benz-dna-mastery)
- gate + VDISPHASH ยังทำงานเป็นโครงสร้าง ถ้า owner สั่งเปิด auto กลับ (AUTOFIX=True): นับ inflight = หน้าที่ status ยังอยู่สถานะ dispatch (🔧) และ md5(verdict) ตรงกับที่ยิงไปแล้ว (state `verdict-dispatch-hash.tsv`) — ถ้า inflight ≥ 1 ห้ามยิงรอบใหม่ รอจนหน้านั้นพลิก 🧬 แล้ว watcher ยิงตัวถัดไปเอง
- dispatch ใหม่จับด้วย **md5 hash ของ verdict** ไม่ใช่ pid เดียว — verdict รอบใหม่ = ยิงได้ รอบเดิม = ข้าม

## ลำดับคิว: แอปหยิบแบบ newest-first
- task ที่สร้างทีหลังถูกหยิบก่อน (loop task แซงงานแก้เก่า 2 ชม. ได้) — ต้องการให้งานไหนวิ่งก่อน = re-stamp `"createdAt"=now()` งานนั้น

## กับดัก SQL ผ่าน docker exec
- **SQL ที่มีข้อความไทยผ่าน heredoc `docker exec psql <<EOF` = DDL ตก encoding แบบเงียบ (CREATE ไม่เกิด ไม่มี error)** — เขียน .sql ลงไฟล์ → `docker cp` → `psql -f` เสมอ แล้วยืนยันด้วย query ตรวจ object จริง
- **UPDATE ข้ามตารางต้องมี alias**: `UPDATE runs r SET ... FROM tasks t WHERE t.id=r."taskId"` — เขียน `UPDATE runs SET x WHERE t.id=...` ตรง ๆ = `missing FROM-clause entry for table "t"`

## Notion File Upload API (แนบรูปปกเข้าหน้า) — 3 ขั้น + กับดัก
1. `POST /v1/file_uploads` body `{"mode":"single_part","filename":"x.jpeg","content_type":"image/jpeg"}` — mode ต้องเป็น `single_part` (`single_file` = 400 validation)
2. ส่ง binary: `POST <upload_url>` แบบ multipart `-F file=@...` พร้อม header **ทั้ง `Authorization` และ `Notion-Version`** (ขาด Notion-Version = 400 missing_version; ขาด Auth = 401) — รอ status ตอบ `uploaded`
3. แนบ: `PATCH /v1/pages/{id}` body `{"cover":{"type":"file_upload","file_upload":{"id":"<id>"}}}` — response จะคืน `cover.type = "file"` (ไม่ใช่ file_upload) อย่าใช้ type ใน response เป็นตัวตรวจความสำเร็จ · แนบทันทีหลัง send อาจชนกับการประมวลผล — เว้น 2 วินาที
- เวอร์ชัน API ที่รองรับ: `2022-06-28` ใช้ได้ปกติกับ flow นี้

## เริ่มคิวใหม่ / รีทริกงาน
- ล้างค้างเพื่อเริ่มใหม่ = `UPDATE tasks SET status='failed' WHERE status IN ('queued','running')` + ดับ runs running เช่นเดียวกัน — ตามด้วย query นับยืนยัน = 0 ก่อนรายงาน owner
- งานที่ dispatcher mark failed แล้ว การ re-stamp `"updatedAt"=now()` **ไม่ก่อให้เกิด run ใหม่** — ต้อง INSERT routine `@once` ใหม่ (task ใหม่ถูกหยิบทันที)
- `routines` มี `threadId` — ใส่ id ของ thread ห้อง (`threads."groupId" = chat_groups.id`) ทำให้งานวิ่ง+รายงานในห้องด้วยกฎ Working Out Loud ที่ `teamChatRules`; ไม่ใส่ = บอททำงานใน thread ส่วนตัว ทีมไม่เห็นกัน (โยนงานทิ้งงาน ไม่ใช่ทีมประชุมกัน)

## Forensics: อ่านสถานะคิวให้ถูกก่อนสรุป/ล้าง
- **`tasks."createdAt"` ไม่ใช่เวลาสร้างจริง** — fleet retry re-stamp createdAt=now() ทุกครั้งที่ดันกลับคิว; หน้าต่าง purge/ตรวจงานใหม่ filter ด้วย `"updatedAt"` เท่านั้น (เคส: หน้าต่างล้างค้าง 06:20-06:45 UTC หา task ไม่เจอเพราะโดน bump เป็น 08:24)
- **task status ล้าหลัง run status** — runs `running` ได้ขณะ task ยังโชว์ `queued` (สถานะ task ไม่ flip ตาม) — สรุป "บอทยังไม่เริ่มทำ" ต้องดู `runs` ประกอบเสมอ ไม่งั้นสั่งยิงซ้ำทับงานที่กำลัง render อยู่
- **error อยู่บน `runs.error` เท่านั้น** — tasks ไม่มีคอลัมน์ error (UPDATE/SELECT t.error = ERROR)
- **เช็คชื่อคอลัมน์ด้วย information_schema ก่อนเขียน SQL ทุกครั้ง** — ชื่อที่เดาแล้วพลาด: bots ไม่มี `model`/`summary` (มี `modelProvider`/`modelId`/`modelCredentialId`), bots."userId" NOT NULL, chat_group_members ต้องใส่ `id` เอง (ไม่มี default)

## ก่อน dispatch งานชุดใหญ่ — ตรวจสถานะ per-target ก่อนเสมอ
- dispatch งานซ้ำประเภทเดียวหลายเป้า (เช่น gen ปกทุกหน้า) ต้อง filter เฉพาะเป้าที่ขาดจริงก่อน INSERT — ยิงทับงานที่มีอยู่แล้ว = เสียโควตา/โมเดลเปล่า + งานซ้ำซ้อน
- dispatch เกินแล้ว = ยกเลิกทันที 3 ขั้น: `UPDATE routines SET active=false WHERE ...` + fail spawned tasks (queued/running) ที่ prompt อ้าง page id ตัวนั้น + ยืนยันเหลือเฉพาะงานจำเป็น

## นักเขียนหลายตัวช่วยกัน (load balancer)
- คิวฝั่งค้างเกิน cap และอีกฝั่งว่าง (queued+running = 0) → `UPDATE tasks SET "botId"=<ตัวช่วย> WHERE id=<หัวคิว> AND status='queued'` — ย้ายบน task row เดิม: งาน 1 ชิ้น = ผู้ทำ 1 คน ห้าม duplicate ข้ามบอท
- ตัวช่วยต้องมาตรฐานเดียวกัน (อ่านไฟล์ lessons/instruction ชุดเดียวกัน — sync ทุกครั้งที่แก้) และ QC ตรวจเหมือนเดิมไม่สนว่าใครเขียน — เพิ่มจำนวนบอทไม่ใช่คำตอบของคุณภาพ การถกในห้องต่างหาก
- สร้างนักเขียนใหม่ = สคริปต์ `~/hermes-agent/scripts/create-rakazo-bot.sh` (บอท+thread คู่กัน ตรวจให้ในตัว — บอทไร้ thread = spaces/list 404 แอปจอดำ)

## Fleet health-gate + auto-kill (กันเผา token ใส่ระบบตาย)
- ก่อน dispatch งานใหญ่ ดูสุขภาพ fleet จาก runs 20 นาทีล่าสุด: **failed ≥3 และ completed = 0 = fleet ไม่แข็ง → ระงับ dispatch ทุกประเภท** งานเก็บคิวไว้ ไม่ยิงเพิ่ม — มี run สำเร็จแม้แต่ตัวเดียว = ปลุกกลับอัตโนมัติ (watcher pass 6.5 ทำอยู่แล้วทุก 5 นาที)
- **run running เกิน 60 นาที = kill อัตโนมัติ** (`UPDATE runs SET status='failed', "error"='auto-kill...'`) — run ผีกิน slot ของ fallback สุดท้ายแล้วคิวหลังตายตามทั้งแถว
- WHY: run ที่ล้มยังจ่าย prompt token เต็ม (บรีฟ+LESSONS = หลายหมื่น token ต่อรอบ) และ fallback ภายใน run เดียวลองหลาย provider = จ่ายซ้ำ 2-3 เท่า — วันที่ fleet ตายทั้งวัน 72% ของ runs ล้ม เผาหลายแสน token ได้งานไม่ถึงสิบชิ้น ยิงใส่ระบบตาย = ค่าเสียหายใหญ่กว่างานที่รอ
- โครงสร้างเปราะ: fallback สุดท้ายมีทางเดียว (gemma local slot เดียว) — โควตาตัวบนหมดพร้อมกัน = ทุกบอทกองที่ gemma แล้ว timeout เป็นโดมิโน อาการนี้แก้ที่ fuel ไม่ใช่ยิงเพิ่ม