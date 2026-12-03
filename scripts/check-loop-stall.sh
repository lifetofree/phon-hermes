#!/usr/bin/env bash
# check-loop-stall.sh — จับวงจร AW↔Benz ที่นิ่ง: หน้า Status=🔍 Benz review ไม่แก้ >30 นาที
# และ Benz ไม่มี run ใหม่ >40 นาที → ยิง AW ต่อเอง (nudge 1 ครั้ง/2 ชม./บท)
BENZ="cmxc4j1lfzg1eye3n97yzzc773"
AW="cmwj6srhr9p7fpa1ehmbsgd5k"
SPACE="47b98329ab2ebec3a6bb65c2ca2e240a"
USER_ID="Y4aTxhNrF9OTEEwLDx9zqqQ0yNYK1wKp"
DONE_DIR="/home/lifetofree/hermes-agent/books-batches/.stall-done"
mkdir -p "$DONE_DIR"

STALLED=$(python3 - <<'PYEOF'
import json, os, urllib.request
tok = os.environ.get('NOTION_API_KEY') or os.environ.get('NOTION_TOKEN')
req = urllib.request.Request("https://api.notion.com/v1/databases/3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520/query", method='POST',
    data=json.dumps({"page_size":20,"filter":{"or":[{"property":"Status","select":{"equals":"🔍 Benz review"}},{"property":"Status","select":{"equals":"📝 Metadata"}}]}}).encode(),
    headers={"Authorization":"Bearer "+tok,"Notion-Version":"2022-06-28","Content-Type":"application/json"})
d=json.load(urllib.request.urlopen(req))
from datetime import datetime, timezone
now=datetime.now(timezone.utc)
for p in d.get('results',[]):
    note=''.join(x.get('plain_text','') for x in p['properties'].get('Review Note',{}).get('rich_text',[]))
    if 'BODY FROZEN' in note: continue  # ธง 🧊 freeze (owner decree) — ห้าม nudge หน้านี้ทุกกรณี
    t=''.join(x.get('plain_text','') for x in p['properties'].get('Name',{}).get('title',[]))
    ed=datetime.fromisoformat(p.get('last_edited_time'))
    if (now-ed).total_seconds() > 30*60:
        st=p['properties'].get('Status',{}).get('select',{}).get('name','')
        print(p['id'] + "\t" + st + "\t" + t)
PYEOF
)
[ -z "$STALLED" ] && exit 0

BENZ_RECENT=$(docker exec rakazo-postgres-1 psql -U rakazo -d rakazo -t -c "SELECT count(*) FROM runs WHERE \"botId\"='$BENZ' AND \"createdAt\" > now() - interval '40 minutes';" 2>/dev/null | tr -d ' \n')
[ "$BENZ_RECENT" != "0" ] && exit 0

echo "$STALLED" | while IFS=$'\t' read -r PID TITLE; do
  MARK="$DONE_DIR/$(date +%Y%m%d%H)-$PID"
  [ -e "$MARK" ] && continue
  echo "[loop-stall] จับวงจรค้าง: $TITLE — ยิง AW ต่อ"
  TID="st$(date +%s)$RANDOM"
  cat > /tmp/st_task.sql <<SQL
INSERT INTO tasks (id, "spaceId", "botId", "threadId", "userId", prompt, status, "createdAt", "updatedAt")
VALUES (
  'cmx$TID',
  '$SPACE',
  '$AW',
  (SELECT "threadId" FROM tasks WHERE "botId"='$AW' ORDER BY "createdAt" DESC LIMIT 1),
  '$USER_ID',
  'ระบบตรวจพบวงจร AW↔Benz ค้าง (หน้า "$TITLE" ไม่แก้ >30 นาที + Benz ไม่มี run >40 นาที):
ทำตาม Loop protocol ทันที: เขียนรายงานลง /mnt/inbox/aw-reports/loop-status.md ว่า Benz พูดอะไรล่าสุด แล้วหาก Benz ผ่าน = flip 🧬 DNA review แล้วรายงานรอ owner ทำรอบ DNA (ห้ามพุ่ง 🟦 Ready เด็ดขาด — 🟦 ได้เฉพาะหลัง 📝 Metadata ครบ PART 5 ตาม decree) / ยังไม่ผ่าน = แก้และยิง Benz รอบใหม่ทันที',
  'queued', now(), now()
);
SQL
  docker cp /tmp/st_task.sql rakazo-postgres-1:/tmp/st_task.sql && \
  docker exec rakazo-postgres-1 psql -U rakazo -d rakazo -f /tmp/st_task.sql > /dev/null 2>&1 && \
  docker exec rakazo-postgres-1 psql -U rakazo -d rakazo -c "INSERT INTO runs (id, \"spaceId\", \"botId\", \"threadId\", \"taskId\", \"userId\", status, trigger, \"createdAt\", \"updatedAt\") SELECT 'run$TID', '$SPACE', '$AW', \"threadId\", 'cmx$TID', '$USER_ID', 'queued', 'user', now(), now() FROM tasks WHERE id='cmx$TID';" > /dev/null 2>&1
  touch "$MARK"
done
