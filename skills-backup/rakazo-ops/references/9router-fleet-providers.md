# 9router — เพิ่ม/ถอด provider ผ่านตาราง + OpenCode Go recipe

## เพิ่ม provider ใหม่ (SQLite ~/.9router/db/data.sqlite — ไม่ผ่าน UI)
- `providerNodes` = นิยาม: id = `openai-compatible-chat-<uuid>`, type `openai-compatible`, data JSON `{"prefix":"<prefix>","apiType":"chat","baseUrl":"<url>"}`
- `providerConnections` = credential: id/provider = node id เดียวกัน, authType `apikey`, data JSON `{"apiKey":…,"testStatus":"active","providerSpecificData":{…ย่อของ node…}}`
- `combos.models` อ้างด้วย `"<prefix>/<model-id>"` — id ต้องมีจริงใน `/v1/models` ของปลายทาง; ตัวหน้าวิ่งก่อน ล้มเหลว/ว่าง = ข้ามไปตัวถัดไป
- หลัง UPDATE ต้อง `docker restart 9router` (~10 วิ) — router ถือ in-memory copy; และระวัง backoff cache (log "reset after Ns") — ทดสอบซ้ำหลังหมดหน้าต่าง backoff ไม่งั้นอ่านเป็น 502 ทั้งที่ fix แล้ว
- ตัด provider ตาย: backup ก่อน (`sqlite3 db " .mode insert providerNodes" "SELECT …" > ~/.9router/backup/<name>.sql`) แล้ว DELETE ทั้งสองตาราง + grep combos ให้ไม่มี prefix ค้าง

## OpenCode Go (subscription $10/เดือน)
- Go ยิงที่ `https://opencode.ai/inference/go/openai/v1/chat/completions` + header `x-opencode-session: <ค่าคงที่อะไรก็ได้>` — ขาด header ตอบ MissingSessionID
- key `oc_sk_` ยิง `/zen/v1` = ช่อง pay-as-you-go (ยอดว่าง → 402) **ไม่ว่า key สร้างจากหน้าไหน** — ความต่าง Go/PAYG อยู่ที่ ENDPOINT ไม่ใช่หน้าที่สร้าง key
- 9router แนบ custom header เองไม่ได้ → systemd user unit `zen-go-proxy` (port 8091, bind 0.0.0.0, script `~/.hermes/scripts/zen-go-proxy.py`) แทง header แล้ว forward — node baseUrl ชี้ `http://172.18.0.1:8091`
- ราคา: $10/เดือนคงที่; allowance แยกต่อโมเดล หน้าต่าง 5 ชม.แบบเลื่อน (gpt-5.6-luna 2,050 / kimi-k3.1-pro 147 / beam-free ไม่กิน) — response `billing_source:"go"` = นับกอง Go ไม่ตัดเครดิต; pricing.md มีราคา legacy ปน ($0.02 = โครงการก่อน 13 พ.ย. 2026 ใน US) — อ่านพร้อมวันที่เสมอ
- combo quirk: client non-stream → router เดินโซ่ถึงตัวสุดท้ายแล้วส่ง as-is (log "returned empty (no-content)" หลอกกับ reasoning models + max_tokens ต่ำ); **stream:true ทำงานถูก** — ตัดสินสุขภาพโซ่จาก stream call เท่านั้น

## ผูก native Notion MCP ให้บอทรายตัว (กันบอทไปขอ Composio connect)
- `INSERT INTO bot_mcp_servers` (id แบบ cuid ยาว ~25, spaceId/userId คัดจากแถว Chief, botId เป้าหมาย, serverId = แถว Notion ใน mcp_servers, "allowAllTools"=true, "allowedTools"='[]')
- บอทไม่มีแถวนี้ = ไม่เห็น tool เลย และจะไปขอ connect ช่อง Composio ให้ owner กด (เคส Image Gen); หลังผูก dispatch task สั่งใช้ tool ชื่อจริง (notion-search/notion-fetch) + ห้ามขอ connect ผ่าน Composio อีก

## ตัดสินว่า provider ตัวไหนตาย
- ยิง chat จิ๋ว 1 token ผ่าน key นั้นตรงปลายทาง — 401 `token expired` = grant หมดอายุ (ตามวันสิ้นแผน ไม่เกี่ยวยอดคงเหลือ); 402 = credits ว่าง; 401 INVALID_TOKEN จาก OAuth = ต้อง login ใหม่
- provider ตัวตายใน combo = dead hop กิน latency ทุกครั้งที่โซ่ไหลผ่าน — ถอดออกดีกว่าคงไว้

## เรียงลำดับ combo เพื่อคุมโควตา subscription (ฟรีก่อน จ่ายทีหลัง)
- หลักการ: allowance ของ subscription แยกต่อโมเดล หน้าต่าง 5 ชม.แบบเลื่อน และโควตา weekly/monthly ของแพลนถูกกินที่หัวโซ่ก่อนเสมอ — โมเดลโควตาเล็กอย่าง kimi-k3.1-pro ห้ามเป็นหัวของงานประจำวัน, โมเดลที่ไม่กินสิทธิ์ (beam-free) หรือฟรี tier เป็นหัว, โมเดลเสียเงินไว้เป็น escalation เมื่อตัวบนล้ม/งานหนัก
- ทำ: backup แถวก่อน (`sqlite3 db ".mode insert combos" "SELECT * FROM combos WHERE id=...;" > ~/.9router/backup/combos-pre-reorder-<ts>.sql`) → `UPDATE combos SET models='["<prefix>/<model>", ...]' WHERE id=...` (ลำดับ array = ลำดับ fallback) → `docker restart 9router` → ยิง probe แบบ **stream:true** ผ่าน fleet endpoint แล้วอ่าน field `"model"` ใน response เพื่อยืนยันหัวโซ่ใหม่ (ห้ามตัดสินจาก non-stream — ดู combo quirk ด้านบน)
- รายงานข้อจำกัดให้เจ้าของทราบด้วยเสมอ: หัวโซ่ฟรี = คุณภาพรองลง ถ้าผลงานตก ปรับกลับแบบกำหนดเวลา (เช่น ใช้ตัวจ่ายเงินเฉพาะช่วงเช้า) ได้ด้วยสูตร UPDATE เดียวกัน
