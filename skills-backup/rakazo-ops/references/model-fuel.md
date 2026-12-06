# Model fuel routing — โซ่โมเดลของฟลีต (9router combos + OpenBot roles)

> ลำดับที่ owner ตั้ง (tier ปัจจุบัน): **MiniMax Flash หัวโซ่ → kimi-k3.1-pro → luna; gemma local ปิดท้ายทุกโซ่** · luna = OpenBot role `approval` เท่านั้น (approve model — ห้าม pin เป็น main ของบอท) · **GLM = ของ Hermes เดี่ยว ห้ามใส่ fleet chain ทุกกรณี**

## ที่อยู่ของแต่ละ config
- **9router combos** (fleet-quality/chain/mid): host sqlite `~/.9router/db/data.sqlite` ตาราง `combos` — คอลัมน์ `models` = JSON array ของ `provider/model` เรียงจากหัวโซ่ลงไป; แก้แล้วต้อง `docker restart 9router` แล้ว probe ทุกโซ่
- **OpenBot role settings**: rakazo postgres `user_model_role_choices` (PK userId+role+position · provider `'openai-compatible'` · role ∈ `main`/`approval`/`computer`) — plaintext แก้ SQL ได้ app อ่านสดต่อ call; space overrides อยู่ `space_model_role_choices`
- **Credentials**: `user_model_credentials` — secret **เข้ารหัส แก้ผ่าน console เท่านั้น** (ห้าม UPDATE SQL)

## วินิจฉัย run ที่พัง — อ่าน `runs.error` JSON ก่อนเสมอ
`primaryError` (timeout/stall ของโมเดลนำ) + `backups[]` (สถานะ/เหตุผลรายตัวของ backup) บอกชั้นที่พัง:
- `401 "API key required for remote API access"` = credential ที่ชี้มาที่ 9router **ไม่มี/มี key ผิด** — credential ไหน baseUrl เป็น 9router ต้องถือ 9router key (`rakazo-fleet-v2` — active ไม่จำกัดสิทธิ์) ไม่ใช่ key ของ zen/glm/minimax; พังนี้แล้ว backup path ตายทั้งสาย แม้ combo ข้างในมี gemma ให้ตก เพราะ app ตัดก่อนถึง
- `402` = balance ของ provider หมด — **probe ใหม่ก่อนเชื่อว่ายังตาย** (balance กลับมาเองได้)
- `400 region / hosted outside Europe and the United States` = โมเดล OpenCode ติด privacy region — ต้อง flip region ใน OpenCode console ก่อน (deepseek-v4.1-flash ยังติดอยู่ อย่าวางหัวโซ่)
- `410 Gone` = โมเดลถูกถอดจาก catalog แล้ว (beam-free, crouton-alpha-free) — ถอดออกจาก combo
- stall/timeout ลอย ๆ ไม่มี error ชัด = เช็ค **quota window ของ OpenCode Go ก่อน** (5-hour window เต็ม 100% → zen stream สะดุดกลางทาง ไม่ใช่โมเดลพัง — รอ window รีเซ็ต) แล้วค่อยสืบเทคนิค

## Probe recipe (ใช้ยืนยันก่อน/หลังแก้ทุกครั้ง)
```python
# key = sqlite apiKeys; POST http://127.0.0.1:20128/v1/chat/completions
# {"model": "<combo หรือ provider/model>", "max_tokens": 250-300, "stream": false}
# อ่าน r['model'] ยืนยันว่าใครตอบ (combo อาจตกไปตัวถัดไป) — ถ้าตอบด้วย gemma ทั้งที่หัวโซ่คือ zen/minimax = หัวโซ่ล่ม ใช้ได้แต่คุณภาพต่ำ
```
- reasoning model (kimi-k3.1-pro) กิน token คิดยาว — probe ด้วย max_tokens ≥ 300 ไม่งั้นได้ content ว่าง (ตอบอยู่ใน reasoning_content)

## กติกาเวลาแก้
- แก้ combo/role = แก้สดได้เลย (owner อนุมัติล่วงหน้า) **แต่ต้องรายงาน "แก้อะไรไปบ้าง" ทุกครั้ง** (ดูกฎหัว SKILL.md)
- failed run **ไม่ retry เอง** — re-dispatch ทุกครั้ง: ยิงซ้ำผ่านไฟล์ใน `dispatch-requests` หรือ INSERT `routines` แบบ `crons='{"@once"}'` + `nextRunAt=now` ตรง (ดู pattern ใน `~/hermes-agent/scripts/rakazo-dispatch-watcher.py`)
- ถ้า primary ล่มวงกว้างและงานต้องไปต่อ: ย้ายงานเบาขึ้น gemma-head ชั่วคราวได้ **แต่ต้องแจ้ง owner พร้อมเหตุผล แล้วคืน tier เดิมเมื่อโมเดลกลับมา**
