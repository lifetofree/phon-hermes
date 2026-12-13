# Webhook ของ OpenBot (signal.openbot.run) + CEO-Dispatcher Script

## โครง webhook trigger
- Route ต่อ workflow เก็บใน db: `workflow_trigger_webhooks` (workflow_id, node_id, route_id, secret_ciphertext [เข้ารหัส อ่านไม่ได้], url, created_at)
- URL: `https://signal.openbot.run/v1/webhooks/<route_id>` · secret แสดงใน UI ครั้งเดียวตอนสร้าง node
- Workflow มีได้หลาย trigger: schedule + webhook พร้อมกัน (copy ใช้ pattern นี้)

## การ sign (Svix มาตรฐาน)
```python
key = base64.b64decode(secret.split('whsec_')[1])
payload = json.dumps({...}, ensure_ascii=False)  # sign ไบต์เดียวกับที่ส่ง
content = f'{msg_id}.{ts}.{payload}'  # ts = unix วินาที (ไม่ใช่ ms), msg_id = msg_<uuid>
sig = 'v1,' + base64.b64encode(hmac.new(key, content.encode(), hashlib.sha256).digest()).decode()
headers = {'svix-id': msg_id, 'svix-timestamp': ts, 'svix-signature': sig}
```
- HTTP semantics ของ gateway: ไม่มี header = 401 · sign ผิดรูปแบบ (content อื่น/ms/prefix อื่น) = 401 · sign รูปแบบถูกแต่ key ไม่ตรง = 400 empty body
- ทดสอบด้วย curl หรือ python urllib ได้ (UA ไม่เป็นปัญหา ต่างจาก opencode.ai)

## บั๊ก 0.87 (11 ธ.ค. 2026) — issue nightly-labs/openbot#28606
- อาการ: sign มาตรฐานถูกต้อง + secret สดจาก UI (สร้าง node ใหม่/copy ซ้ำ) ก็ยัง 400 ทุก route (draft/image/copy) — ผ่านล่าสุดบน 0.85 ก่อนอัปเดต
- สรุป: gateway ถือ secret คนละตัวกับที่ UI โชว์ (rotate ตอน migrate) — แก้ฝั่งเราไม่ได้ รอ OpenBot
- นาฬิกาเครื่อง: เทียบกับ Google Date header ก่อนเสมอ อย่าสรุปว่า clock drift

## กฎของแอป: อะไรจุด workflow ได้
- เฉพาะ (1) ข้อความของคนจริงในแชท/thread (2) webhook (3) schedule node ในผัง
- Routine ของ agent (scheduled turn) **สั่งรัน workflow ไม่ได้** — เช็ค/รายงานได้อย่างเดียว
- บทเรียน: CEO dispatcher routine (f414a05a) เลยถูกแทนด้วย script ฝั่ง Hermes

## CEO-Dispatcher Script (แทน routine)
- `~/.hermes/scripts/ceo_dispatch.py` + cron `ceodisp01` (no_agent, */10 ช่วง 2-10 UTC = 9-18 ไทย, deliver local) — 0 GLM
- Logic: เช็ค Notion (Research Topics เลือกแล้ว / CD 🔧🔍 → ยิง draft · CD 📥 → ยิง copy) · กันซ้ำ: เช็ค workflow_runs status=running ก่อนยิง + state file throttle 15 นาที
- Config WEBHOOKS ในไฟล์ = url+secret 3 สาย — ใส่ secret สดครั้งเดียว script ยิงเองตลอด; ถ้า gateway ยังพังมัน retry ทุก 10 นาที self-heal เมื่อ OpenBot แก้
- อย่าเปิด CEO routine ใน OpenBot ซ้ำ — เช็คซ้อน เผา token เปล่า
