# Notion blocks + OpenBot db gotchas (เรียนจากงานจริง 9 ธ.ค. 2026)

## Parsing Notion timestamps in Python (age checks, dedupe sweeps)
Notion returns ISO stamps with milliseconds (`2026-12-25T10:21:00.000Z`). Split before parsing: `s.replace("T", " ").split(".")[0]` then `calendar.timegm(time.strptime(s, "%Y-%m-%d %H:%M:%S"))`. Two failure modes, both silent:
- `strptime("%Y-%m-%d %H:%M:%S")` RAISES on the `.000` remainder — a `try/except ValueError: continue` around it turns that into a silent skip of EVERY row, so a guard/dupe-sweep reports 'no rows' forever while claiming to run.
- Never `time.mktime` on the parsed stamp — Notion times are UTC and mktime reads them as LOCAL, inflating computed ages by the UTC offset (here +7h, enough to trip a ≥30-min threshold instantly on brand-new rows once the parse bug is fixed).
Verify age math against one known row before trusting the sweep.

## Notion blocks API
- PATCH /v1/blocks/{block_id}/children = append ลงในลูกของ block นั้น → **nest/indent** (ไม่ใช่ย้ายตำแหน่ง) — ต้องการระดับบนสุดใช้ PATCH /v1/blocks/{page_id}/children
- append ทุกครั้งต้องมี type wrapper: {"object":"block","type":"paragraph","paragraph":{"rich_text":[...]}} — ลืม wrapper = 400 validation_error
- `after` param ใช้ได้จริงบน page-level children (ทดสอบ: บล็อกไปอยู่หลัง block อ้างอิงถูกต้อง) — แต่ **prepend ก่อน block แรกทำไม่ได้** (ไม่มี block ก่อนหน้าให้ชี้ after) — ย้ายอะไรขึ้นบนสุดต้อง rebuild
- rich_text objects ที่ fetch มา **ห้าม reuse หลัง mutate** (aliasing — เขียนทับข้อความต้นฉบับโดยไม่ตั้งใจ) — สร้าง object/string ใหม่เสมอ
- แก้เสร็จ re-fetch ยืนยันทุกครั้ง

## OpenBot db (openbot.db)
- workflow_nodes INSERT ต้องมี NOT NULL: position, x, y, width, height (canvas layout) — หา MAX+1 ก่อน
- workflow_edges INSERT ต้องมี position
- cancel run ที่วนอยู่: UPDATE workflow_runs SET status='stopping' (enum: running/approval/stopping/done/failed/stopped) — engine เช็คแล้วหยุดเอง
- **trigger node ที่ INSERT เองผ่าน workflow_nodes ไม่ยิง** — scheduler อ่านตาราง workflow_triggers; INSERT แถวตรง ๆ (workflow_id, node_id, kind='schedule', timezone, schedule_json, next_due_at) = arm ได้จริง (ยืนยัน run ยิงตรงเวลา 14:30 ✓)
- walk engine อ่าน workflow_nodes/workflow_edges live ทุก run — edge surgery เห็นผลรอบถัดไปทันที

## บทเรียนดีไซน์กราฟ (บท C4)
- condition node ที่กรองจาก output ของ node ก่อนหน้า ห้ามวางตัดหน้า node ที่มี gate คิวของตัวเอง — Distiller (Research Topics) NO WORK ไม่ได้แปลว่า AW (Drafts gate b2-b4) ไม่มีงาน — ฐานต่างกัน
- ตัวอย่างผิด: C4 จบ run ก่อน AW → งาน 🔧 แก้ตาม verdict ค้าง 2 ชม. โดยไม่มีใครแก้

## Notion File Upload API (attachments — v2025-09-03)
- Flow: POST /v1/file_uploads {mode:"single_part", filename, content_type} → POST the bytes to the returned upload_url as multipart field `file` → GET status until `uploaded` → attach with an image block {"type":"image","image":{"type":"file_upload","file_upload":{"id":...}}} appended via PATCH children.
- **Version split is mandatory:** file_uploads + file_upload attach require `Notion-Version: 2025-09-03` on EVERY request (the send step 400s missing_version without it); keep blocks GET and databases/query on `2022-06-28` — under 2025-09-03 databases/{id}/query returns Invalid request URL (endpoint renamed).
- The send endpoint is multipart/form-data with field name `file`; raw-binary or missing multipart field returns body.file should be defined.
- **Unbound uploads expire (~1 h)** — an image block whose file was never properly bound serves 403 forever (broken-image icon). After embedding covers, GET the block and fetch the file URL to confirm 200; cross-integration keys (upload with token A, attach with token B) also 403.
- Re-embedding over a dead image block: DELETE the dead block, then PATCH children with `after` = the block that preceded it (keeps position); append-without-after drops the image at page end.

## big-pickle / Gemini refusals
- big-pickle = โมเดล Gemini ฟรีบน OpenCode Zen — cap การใช้งานแยกจาก credit ที่เติม
- Gemini ปฏิเสธทันทีถ้ามีรูปเข้า chat history ("such as an image that the agent opened") → agents ห้ามเปิด/โหลดไฟล์รูป (copy task มีกฎนี้แล้ว rev 37)
- fallback ที่พิสูจน์แล้ว: antigravity/gemini-4-hydrogen (~$0.02-0.17/call)
