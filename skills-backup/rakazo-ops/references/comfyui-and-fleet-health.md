# ComfyUI VRAM + fleet health (บทเรียน 4 ธ.ค. 2026)

## ComfyUI VRAM ค้าง = render ช้า/ล้ม
- เคส: GPU1 จำโมเดลเก่า 14.9GB ทั้งที่ 0% util → render ใหม่แย่ง VRAM = ช้าจนล้ม
- เคลียร์: `POST http://127.0.0.1:8190/free` body `{"unload_models":true,"free_memory":true}` (port เช็คจาก `pgrep -fa ComfyUI`) → VRAM กลับ 316MB ทันที
- กฎถาวรใน instructions Image Gen แล้ว: render เสร็จต้อง POST /free ทุกครั้ง

## แนบปกเองเมื่อ Image Gen render เสร็จแต่ attach ไม่ลงหน้า (เคส 4 ธ.ค. รอ 40+ นาที)
- ไฟล์ render จริงอยู่ `~/ComfyUI-Shared/output/imagegen/` (ไม่ใช่ ~/ComfyUI/output — ดู --output-directory จาก pgrep)
- ตรวจภาพก่อนด้วย vision ว่าตรงบท; แล้วแนบเอง: ① POST /v1/file_uploads {mode:single_part} ② POST /v1/file_uploads/{id}/send แบบ **multipart -F file=@...;type=image/png** (ส่ง binary ตรง upload_url = 401) ③ PATCH /blocks/{pid}/children children=[image file_upload id] + **"after": <first block id>** = ตำแหน่ง 2 (house style)
- กับดัก: append ไม่มี after = รูปไปท้าย body เสมอ (copy row ยอมรับได้) · `after` ใช้ได้กับบางหน้า — ถ้า 400 "embed should be defined" ให้ตัด after แล้ว append ตรง ๆ (อย่าลองซ้ำด้วย after) · S3 prod-files URL แนบแบบ external ไม่ได้ (400) — ใช้ file_upload ใหม่จากไฟล์จริง
- alt text/caption บน image block: caption ใน children append = **ได้/พังสุ่มตามหน้าและ version** (หน้าหนึ่งได้ อีกหน้า 400 "caption should be not present" ทั้ง version เก่า-ใหม่) — อย่าเสียเวลา retry: append แบบไม่มี caption (ทำงานเสมอ) แล้วให้ alt จริงอยู่ที่ property `AltText` ของแถว Adduckivity (สิ่งเดียวที่เว็บใช้) · PATCH caption บน image block เดิม = 400 เสมอ
- alt text บ้านนี้ = **ภาษาอังกฤษเสมอ** (ตลาดเว็บ = EN) อธิบายภาพจริง + ผูกหัวข้อ เช่น "Cover: Adduckivity duck mascot... — <หัวข้อ EN>" (owner แก้จากไทยเป็น EN 4 ธ.ค. — ทุกบทเป็น EN หมด)
- **alt text ที่เว็บใช้จริง = property `AltText` ของแถว Adduckivity** (rich_text, EN) ไม่ใช่ caption ใน body — copy_to_adduckivity เติมให้อัตโนมัติจาก caption ต้นทาง (ถ้าต้นทางไม่มี caption = AltText ว่าง ต้อง PATCH แถวเอง)
- **รูปบนเว็บครบ 4 ช่อง SEO แบบ WP** (owner 6 ธ.ค.): alt (EN, property AltText) · title (EN, ไฟล์ `.title.txt`) · caption (**ไทย** — แสดงใต้รูปให้คนไทยอ่าน + SEO ไทย, ใส่บน caption ของ image block ใน Notion ด้วย) · description (EN ย่อหน้า, ไฟล์ `.description.txt`) — IG/openbot ส่งครบ 4 ไฟล์ต่อปก ขาดช่อง = ยังไม่จบงาน
- **PATCH หลาย property ใน 1 คำสั่งล้มเงียบได้ (เจอจริง):** ตอบกลับไม่มี `properties` = request ตายกลางทาง (rate limit/ชั่วคราว) — สคริปต์ต้อง raise บน error object แล้วยิงแยกทีละ property ทีละครั้งพร้อมเช็คผลจริง; Notion ยัง 401 พร่ำเพรื่อเป็นระยะ (users/me 200 แต่ query ติดตาม 401) — retry ด้วย backoff แล้วผ่าน ห้ามสรุปว่า token ตาย
- **สถานะหน้าต้นทางหลัง copy: ค้าง 📥 จนกว่าเจ้าของโพสต์จริง** (owner 6 ธ.ค. — flow มาตรฐาน): สคริปต์ copy ทุกตัวห้าม set สถานะหน้า Content Drafts (เคสจริง: inline script set 🟦 หลัง copy ทำหน้าย้อน 📥→🟦 ผู้เขียนเห็นเป็น conflict) · watcher line sync เท่านั้นที่ flip ✅ Published ตามแถว Adduckivity เมื่อโพสต์จริง
- **Copy pass ต้อง idempotent — gate ด้วย FileName ก่อนสร้างแถวทุกครั้ง:** query หาแถว FileName เดิมใน Adduckivity ก่อน POST ทุกครั้ง เจอ = ข้าม — สั่งมือครั้งเดียว + cron watcher วิ่งตามหลัง (copy_done.tsv ไม่รู้จักงานมือ) = ได้สองแถวชื่อเดียวกัน (เกิดจริง 6 ธ.ค.); watcher มี gate นี้แล้ว — สคริปต์ copy มือก็ต้องมีเช่นกัน
- ถ้า render ยังไม่เสร็จ = รอ (Image Gen auto-kill grace 120 นาที) ห้ามแนบไฟล์เก่าแทน
- run ค้าง auto-kill: ทั่วไป >35 นาที (เขียนปกติ 10-20 นาที — เกิน = wedged), Image Gen >120 นาที (render ต้องใช้เวลา)

## Render ปกตรง ComfyUI — สายที่ถูกต้อง = Z-Image Turbo template (ไม่ใช่ SDXL)
- **spec ปกจริง: Z-Image Turbo ผ่าน template `rakazo/shared/comfyui/z-image-template-cover-server.json`** (UNETLoader z_image_turbo + CLIP qwen_3_4b lumina2 + TextEncodeZImageOmni, 608x376, 8 steps cfg1 euler/simple) → resize 606x370 jpeg → เก็บ `rakazo/shared/generated/{YYYYMMDD-cnt-slug}-cover-606x370.jpeg` (ชื่อไฟล์นี้ = ที่เว็บ build หา) — SDXL ที่เคยแนะนำ = ผิดโมเดลผิดสัดส่วนผิดสไตล์ (มาสคอตเพี้ยนทุกด้าน) ใช้ได้เฉพาะฉุกเฉินแล้วยอมรับ drift
- **กับดัก template: มี key `_readme` (string) ปนกับ node — POST ทั้งไฟล์ = 500 "'str' object has no attribute 'get'" ใน validate_prompt** (กราฟถูกทั้งหมดก็เจอ) — กรองเหลือเฉพาะ key ที่เป็น dict มี class_type ก่อนยิง; ดู error จริงได้ที่ `journalctl --user -u comfyui-server`
- **สลับโมเดล = POST /free ก่อนเสมอ**: โมเดลเก่า (SDXL) pin VRAM ทำให้โมเดลใหม่ (Z-Image) 500/OOM แม้กราฟถูก — ถ้ายัง 500 หลัง free = มี render อื่นกำลังวิ่งถือ VRAM อยู่ รอมันจบก่อน
- mascot formula (จาก instructions Image Gen — บังคับใน positive): "a white duck mascot with a mischievous face, wearing a red backwards cap and black glasses, chibi 3D render, fluffy feathers, big head" + scene + ท้าย prompt "no text, no letters, no words in image" · negative ใช้กันสีเพี้ยน: "blue cap, navy hat, red glasses, jacket, clothes"
- **Z-Image Turbo (cfg=1) ทิ้ง attribute ที่อยู่ท้าย prompt เกือบทั้งหมด** — คุณศัพท์ identity ต้องนำหน้าเสมอ และพูดให้ชัดเต็ม: "a white duck mascot wearing big round black sunglasses and a red backwards cap, ..." (แว่นดำเคยหายเพราะเขียนสั้นว่า black glasses แล้ววางท้ายสูตร — สูตร adjective-first ตรง identity ทุกใบที่ render ต่อ)
- SDXL base (1152x704, dpmpp_2m cfg 6-7) = ทางสุดท้าย — identity drift หนัก (หมวกสีผิด/ไม่มีหมวก/แว่นสีผิด เจอจริงทุกแบบ), iterate ≤3-4 (เปลี่ยน seed/phrasing/เติม negative) แล้วเลือกใบดีที่สุด + โน้ตให้ IG regen วันถัดไป (IG ทำ identity ได้ดีกว่าเมื่อ fleet นิ่ง) · script: `scripts/z-image-cover-render.py`

## psql ผ่าน docker exec: multi-column = คั่นด้วย pipe ไม่ใช่ comma
- `psql -t -A -c "SELECT a, b FROM ..."` คืน `0|2` — ถ้า parse ด้วย split(",") = int() crash แบบเงียบ (try/except กลืนไป = guard ตายโดยไม่รู้) — split("|") เสมอ หรือยิง SELECT แยกทีละค่า
- /mnt/inbox = symlink ตาย — path md จริงคือ /home/lifetofree/rakazo-inbox/drafts/ (ls ผ่าน link เห็น แต่ cat ตรง fail)

## สงครามสถานะ: บอทเขียน status ทับคนอื่น — ตัดที่ task ไม่ใช่ run
- บอทที่ Notion-write พังยังเขียน Status ได้ → มัน flip 🟦 กลับ 🔍 ทับงานคนอื่นวนไม่จบ — ดับ run อย่างเดียวไม่พอ เพราะ **dispatcher spawn run ใหม่จาก task ที่ยัง queued เรื่อย ๆ**
- ต้องทำคู่: `UPDATE tasks SET status='failed' WHERE botId=<bot> AND status IN ('queued','running')` แล้วค่อย kill running runs — และตรวจซ้ำ (tasks_active/runs_active = 0) หลังแก้
- ถ้ายัง spawn ใหม่ได้ = มี **routine ต้นทาง** (run ใหม่จะมี from_routine=true) — ปิด routines ทั้งหมดของบอทนั้น (active=false) แล้วรอ ~1 นาทียืนยันไม่งอก; อย่าลืมว่า feeder ซ้ำที่พบบ่อย = cron ของ Chief ที่ซ้ำกับ watcher pass
- ก่อน kill: ดูว่า task/run นั้น = งานจริงค้าง หรือ **Chief reactive loop** (ทุก board edit ปล่อย notification → task ใหม่ → dispatch ลงลึก IG/AW/Scout ได้ 7 ตัวใน 10 นาที) — งานจริงกองค้างจาก reactive loop = fail ทิ้งได้ทั้งก้อนเมื่อปลายทางเสร็จแล้ว
- หลังตัด task ตัดสถานะเอง: ใช้ซ้ำก่อนส่งงานใหม่ ไม่งั้น task เก่า spawn ทับคำสั่งล่าสุด
- เหตุผล: เคส 4 ธ.ค. AW ล้ม 63/71 runs = เผา prompt token หลายแสนได้งาน 8 ชิ้น (72% fail ปกติ 5-44%)
- รูปแบบพัง: โควตาตัวบนหมดพร้อมกัน → fallback ไล่ถึง gemma local (สุดท้าย) → ทุกบอทกองที่ gemma ตัวเดียว (5 connections) → 19s fetch timeout ลูกโซ่ → retry storm
- ทางแก้ที่ทำ: owner เติมโควตา MiniMax; ทางเสริมที่ยังไม่ทำ: llama-server เพิ่ม parallel slot (-np) — ห้าม restart เอง ต้องอนุมัติ

## Watcher passes เต็มรูปแบบ (~/.hermes/scripts/verdict-arrival-watch.sh, ทุก 5 นาที)
meta-fill · 📥 copy gate (ตรวจรูปก่อน — ไม่มีรูป = hold · body ที่ copy ตัดจุดกั้นบนสุดออก — จุดคั่นที่เหลือคงเดิม · เติม Platform default WP/FB/IG/TH ทุกแถว) · 🏁 cover-embed · loop-trigger (task ผูก thread ห้อง Content Drafting cmwk1jd4301hy07nqf73mgvo3) · 🚑 health-gate (fleet ล้ม ≥3/20 นาทีไม่มีสำเร็จ = ระงับ dispatch; ระวัง: psql หลายคอลัมน์คั่นด้วย `|`) · 🔪 auto-kill 35/120 นาที · loop-kill · benz feed (🔍 ค้าง >4 ชม. = ยิง Critic ตรง) · balancer สองทิศ (AW↔AW-2) · **จบเปล่า detector (pass 15)**: Critic จบ run แต่ไม่มี 🔍 ได้ Review Note = 🚨 session เขียนพัง หยุดส่งงาน · **ปกขนาน (pass 14)**: บทถึง 🔍 = ยิง IG ปกทันที (state file cover-dispatch-done.tsv — seed หน้าเก่าก่อนใช้แรก)
- flow v2 ฉบับเต็ม + 4 รูรั่วที่วิเคราะห์: `~/hermes-agent/rakazo/shared/FLOW-V2-PROPOSAL.md` (กฎ: **แก้จุดตันที่แตกจริงก่อนเสมอ ห้ามสร้างระบบ/บอทใหม่ทับท่อที่แตก** — owner decree 4 ธ.ค. หลังเผา token ทุกเจ้าได้งาน 2 บท)

## Content Drafting room flow (owner 4 ธ.ค. — ทีมไม่โยนงานเงียบ)
- **Benz DNA แก้ข้อความเท่านั้น ไม่มีรูป** — ปกทุกบท = สายแยกของ Image Gen (Hermes จัดคิว dispatch) ต้องยิงปกให้บทใหม่เสมอ ไม่งั้นบทไป 🏁 โดยไม่มีรูป (เคส loss-framed-hook 4 ธ.ค.)
- งาน content ทั้งหมดวิ่งผ่านห้อง (threadId ห้อง) — Working Out Loud: รายงานเริ่ม/คิด/ติด/จบในห้อง
- Benz Critic checklist 15 ข้อ + Benz Title format: บน=ข้อเท็จจริงสั้น ล่าง=ตัวเลข/คำเตือนเจาะผู้อ่านไทย เน้นคำ=ตัวเลขหรือคำเตือนเดียว ไม่มี em dash
- **Benz Critic กลับมาปฏิบัติงานแล้ว (probe เขียนผ่าน)** — เหตุพักเดิม = fleet สั่น ไม่ใช่ connection; กฎถาวร: เชื่อว่า "connection พัง" ได้หลัง probe ล้มเท่านั้น (วิธี probe ดู section run completed ≠ งานถูกเขียน) · run จบไม่มีผล ×2 ติด = หยุดยิง + แจ้ง owner
- metric: Benz DNA แก้ 18 จุด/6 บท (4 ธ.ค.) — บทถัดไปต้องลด; โควตา Benz DNA = งบฝึกสอนมีวันหมด → สายในต้องยืนได้

## run completed ≠ งานถูกเขียนลงหน้า — ตรวจ artifact ปลายทางทุกครั้ง
- run status completed + รายงานในห้องปกติ แต่ property/หน้าเป้าหมายไม่เปลี่ยนหลัง retry หลายรอบ = บอทตัวนั้น **session Notion ขาด** (ขาดตอน app restart/quota chaos) — มัน "ทำงานเสร็จ" แต่เขียนไม่ลงไหนเลย
- วินิจฉัย: query หน้าเป้าหมายหลัง run จบ — last_edited/property ไม่เปลี่ยน = ไม่ได้เขียนจริง (ไม่ต้องยิงซ้ำ — ยิงซ้ำ = เผา token ได้ 0 ผล)
- **ก่อนสรุปว่า "session/connection ขาด" ต้องตัดทางเลือกอื่นให้หมด**: ① เทียบ MCP config กับบอทที่เขียนได้ (`bot_mcp_servers JOIN mcp_servers` — ชุดเดียวกัน = config ไม่ใช่ตัวการ) ② ยิง PROBE เขียนเล็ก (append 1 คำลง property ที่มีอยู่ แล้วอ่านกลับ) ③ run จบเปล่าซ้ำช่วง fleet สั่น = tool-call timeout ตลอดวัน ไม่ใช่ connection พัง (เคสจริง: session clear + รอ reconnect ไม่ช่วย — พอ fleet กลับมา probe ผ่านทันทีโดยไม่แตะอะไร)
- probe ผ่าน = กลับหน้างานได้เลย + แก้กฎ "ห้ามยิง" ใน instructions Chief คืนเป็น "ใช้ได้ปกติ" ให้ครบ อย่าทิ้งกฎเก่าค้าง
- ที่ควรทำต่อ (ยังไม่ implement): watcher pass ตรวจ "run จบแต่หน้าไม่เปลี่ยน" = 🚨 alert

## บอทรายงานผิดห้อง = membership ไม่ตรงบทบาท
- บอทรายงานเรื่องที่ไม่ใช่ของห้อง = มันเป็นสมาชิกห้องเก่าจากบทบาทเดิม — แก้ 2 จุดพร้อมกัน: เพิ่ม member ในห้องตามบทบาทปัจจุบัน (ผ่าน chat_group_members, id ต้อง generate เอง) + กฎห้องรายงานคงที่ใน instructions (ห้องไหน = เรื่องไหน)
- อย่าแก้ด้วย instruction อย่างเดียว — membership เป็นตัวกำหนดว่าโพสต์ที่ไหนได้