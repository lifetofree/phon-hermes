#!/usr/bin/env bash
# dispatch-watchdog.sh — trigger จิ๋ว: เจอไฟล์ digest ใหม่ใน outbox → dispatch one-shot ให้ Research Scout
# ทำงานโดย systemd user timer ทุก 15 นาที — ไม่มี LLM, ไม่มีการคิด — แค่ตรวจไฟล์ + INSERT task
INBOX="/home/lifetofree/hermes-agent/content-study/watchdog-inbox"
BOT="cmwj4m5adhxy4qzmaggcvv38a"   # Research Scout (จุดรับแรกตามแผน Chief)
SPACE="47b98329ab2ebec3a6bb65c2ca2e240a"
USER_ID="Y4aTxhNrF9OTEEwLDx9zqqQ0yNYK1wKp"
shopt -s nullglob
for f in "$INBOX"/*.md; do
  base=$(basename "$f")
  case "$base" in AGENT_BRIEF.md|HANDOFF_SOP.md) continue;; esac
  if [ -e "$f.dispatched" ]; then
    # retry guard (owner 2 ธ.ค.): marker ไม่ใช่ปลายทาง — run ที่ fail เกิน 2 ชม. = ปลด marker ยิงใหม่
    ROW=$(docker exec rakazo-postgres-1 psql -U rakazo -d rakazo -t -A -c "SELECT coalesce(r.status,'none') || '|' || coalesce(extract(epoch from now()-r.\"startedAt\")::int, 0) FROM runs r JOIN tasks t ON t.id=r.\"taskId\" JOIN bots b ON b.id=r.\"botId\" WHERE b.name='Research Scout' AND t.prompt LIKE '%$base%' ORDER BY r.\"startedAt\" DESC LIMIT 1;" 2>/dev/null | tr -d ' \n')
    ST=${ROW%%|*}; AGE=${ROW##*|}
    case "$ST" in
      completed) continue;;
      running|queued|waiting_input) continue;;
    esac
    if [ -z "$AGE" ] || [ "$AGE" -lt 7200 ] 2>/dev/null; then continue; fi
    echo "[dispatch-watchdog] retry: $base (last=$ST age=${AGE}s) — ปลด marker ยิงใหม่"
    rm -f "$f.dispatched"
  fi
  echo "[dispatch-watchdog] เจอไฟล์ใหม่: $base — dispatch ให้ Research Scout"
  TID="wd$(date +%s)$RANDOM$RANDOM"
  cat > /tmp/wd_task.sql <<SQL
INSERT INTO tasks (id, "spaceId", "botId", "threadId", "userId", prompt, status, "createdAt", "updatedAt")
VALUES (
  'cmx$TID',
  '$SPACE',
  '$BOT',
  (SELECT "threadId" FROM tasks WHERE "botId"='$BOT' ORDER BY "createdAt" DESC LIMIT 1),
  '$USER_ID',
  'ได้รับ digest ใหม่จาก Watchdog (OpenBot agent ฝั่ง PHON-SERVER) — ทำตามนี้:

ไฟล์ digest: /mnt/hermes-agent/content-study/watchdog-inbox/$base
มาตรฐานการเลือก: /mnt/hermes-agent/content-study/watchdog-inbox/AGENT_BRIEF.md

กติกาบังคับ (จากแผนที่ Chief เสนอ พรอนุมัติแล้ว):
1. ไฟล์ digest ต้นฉบับ = อ่านอย่างเดียว ห้ามแก้ไข (รักษาหลักฐานต้นทาง)
2. เขียนผลรับของเจ้าแยกไว้ที่ /mnt/inbox/watchdog-scout/$base.scout.md (โฟลเดอร์นี้เขียนได้ — ห้ามพยายามเขียนใต้ /mnt/hermes-agent เพราะ mount นั้น read-only)
3. สร้างหน้าใน Notion DB "Research Topics" (database_id 427df8d8-8d8c-815e-98d1-e2f3f0bfb8df, native MCP เท่านั้น) ต่อหัวข้อที่ผ่านเกณฑ์:
   - Name = ชื่อหัวข้อ, Note = สรุปสั้น + ลิงก์ Source, Score = คะแนน Watchdog (ตัวเลข), Verdict = มติ Critic
   - Status = "รอเลือก", Digest date = วันที่ของ digest
   - ห้ามสร้างใน Content Drafts (ฐานนั้นสำหรับหัวข้อที่พรเลือกแล้วเท่านั้น — Image Gen กวาด gen ปกอัตโนมัติ) และห้ามใช้ Idea DB (ห้องส่วนตัวของพร)
4. หลังจบ: สรุปย่อหน้าเดียวว่าได้สร้างกี่หน้า ชื่ออะไรบ้าง',
  'queued', now(), now()
);
SELECT id, status FROM tasks WHERE id='cmx$TID';
-- หมายเหตุ: trigger ต้องเป็นค่าที่ระบบรับ ('user') ไม่ใช่ 'manual' — ค่าผิดทำให้ console โหลด thread ไม่ขึ้น
SQL
  docker cp /tmp/wd_task.sql rakazo-postgres-1:/tmp/wd_task.sql && \
  docker exec rakazo-postgres-1 psql -U rakazo -d rakazo -f /tmp/wd_task.sql > /tmp/wd_task_out.txt 2>&1 && \
  TID_FULL=$(grep -oE "cmxwd[0-9]+[0-9]+" /tmp/wd_task_out.txt | head -1) && \
  docker exec rakazo-postgres-1 psql -U rakazo -d rakazo -c "INSERT INTO runs (id, \"spaceId\", \"botId\", \"threadId\", \"taskId\", \"userId\", status, trigger, \"createdAt\", \"updatedAt\") SELECT 'run$TID', '$SPACE', '$BOT', \"threadId\", 'cmx$TID', '$USER_ID', 'queued', 'user', now(), now() FROM tasks WHERE id='cmx$TID';" > /dev/null 2>&1
  touch "$f.dispatched"
  echo "[dispatch-watchdog] dispatched: $TID_FULL"
done
rm -f /tmp/wd_task.sql /tmp/wd_task_out.txt
