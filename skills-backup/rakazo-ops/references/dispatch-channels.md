# Dispatch channels — file-based handoff queue (moved from SKILL.md)

Depth for the owner-approved file-based handoff system. The always-on dispatch rules (one-shot routine INSERT, never INSERT raw `tasks` rows, `runs.trigger` enum, artifact verification) stay in SKILL.md.

## Dispatch HQ — file-based handoff queue (owner-approved go A+B)
แก้โรค coordinator รายงานว่า 'ส่งงานแล้ว' ทั้งที่ message chain ส่งไม่ถึง (flaky, มองไม่เห็นจากฝั่ง sender) — แก้ 2 ชั้น:
- **ชั้น instructions (snapshot `_bots_instr_backup_20251127` ก่อนแก้เสมอ):** ห้ามรายงาน 'ส่งงานแล้ว' → ใช้ 'สั่งส่งแล้ว ยังไม่ยืนยันว่าถึงปลายทาง' · ปลายทางไม่ขยับใน 15 นาที = ถือว่าไม่ถึง · งานที่ owner รอผล (research→build / review→publish) ให้เขียนไฟล์คำขอที่ `shared/dispatch-requests/<ts>-<target>.md` รูปแบบ `to: <ชื่อบอท>` + `task: <1-3 บรรทัด>` — ไม่พึ่ง message ลอย
- **ชั้น watcher (scripts/rakazo-dispatch-watcher.py, cron `*/5` พร้อม flock):** อ่านไฟล์คำขอ → parse to:/task: → map ชื่อบอท → INSERT one-shot routine พร้อมกฎบ้านท้าย prompt → ย้ายไฟล์เข้า processed/ (format พัง/ไม่รู้จักบอท → failed/ + log `rakazo-inbox/alerts/dispatch-queue.log`) — พิสูจน์ E2E ผ่าน Book Keeper ใน ~2 นาที
- ผลลัพธ์ทางภาษาที่ตั้งใจ: owner เห็นคำว่า 'ฝาก dispatch ผ่าน Hermes แล้ว' = งานเดินแน่นอน; คอลัมน์ instruction ของตาราง bots ชื่อ `instructions` (ไม่ใช่ prompt) — และ snapshot backup ตารางเดียวพอ (สร้างจาก SELECT id, instructions) · whole-column rewrite from a local file: `docker cp <file> rakazo-postgres-1:/tmp/` then `UPDATE bots SET instructions = (SELECT pg_read_file('/tmp/<file>')) WHERE id=…` — verify with `length(instructions)` which counts CHARACTERS, not bytes (Thai text ≈3 bytes/char, so byte-size of the source file triples the DB length figure)

Snapshot before editing the instruction column: `CREATE TABLE <new_backup> AS SELECT id, name, instructions FROM bots;` — one table per edit day is enough.
