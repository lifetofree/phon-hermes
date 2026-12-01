#!/usr/bin/env bash
# check-research-picked.sh — เฝ้า Research Topics DB: หัวข้อที่พร flip Status="เลือกแล้ว"
# → dispatch task ให้ Chief ย้ายเข้า Content Drafts + dispatch AW (Chief ทำงานเอง — ผมแค่ trigger)
# idempotent: จำ id ที่ dispatch แล้วใน .picked-done/
# Part B (1 ธ.ค.): Chief บาง run ทำขั้น 1 แล้วทิ้งขั้น 3 (dispatch AW) → เฝ้า Content Drafts
#   แถว Status="Phon picked" ที่ค้าง >45 นาที = ยิง task ให้ AW ตรง (ไม่ผ่าน Chief) — idempotent ใน .aw-dispatched/
RT_DB="427df8d8-8d8c-815e-98d1-e2f3f0bfb8df"
DONE_DIR="/home/lifetofree/hermes-agent/books-batches/.picked-done"
CHIEF="cmwj2kqkfl1cdznjl9fxz39ik"
SPACE="47b98329ab2ebec3a6bb65c2ca2e240a"
USER_ID="Y4aTxhNrF9OTEEwLDx9zqqQ0yNYK1wKp"
mkdir -p "$DONE_DIR"

PICKED=$(python3 - <<'PYEOF'
import json, os, urllib.request
tok = os.environ.get('NOTION_API_KEY') or os.environ.get('NOTION_TOKEN')
req = urllib.request.Request("https://api.notion.com/v1/databases/427df8d8-8d8c-815e-98d1-e2f3f0bfb8df/query", method='POST',
    data=json.dumps({"page_size":50}).encode(),
    headers={"Authorization":"Bearer "+tok,"Notion-Version":"2022-06-28","Content-Type":"application/json"})
d=json.load(urllib.request.urlopen(req))
out=[]
for p in d.get('results',[]):
    if p.get('archived'): continue
    st=p['properties'].get('Status',{}).get('select')
    if st and st['name']=='เลือกแล้ว':
        t=''.join(x.get('plain_text','') for x in p['properties'].get('Name',{}).get('title',[]))
        out.append({"id":p['id'],"title":t})
print(json.dumps(out, ensure_ascii=False))
PYEOF
)

echo "$PICKED" | python3 -c "
import json,sys
for p in json.load(sys.stdin):
    print(p['id'] + '\t' + p['title'])
" | while IFS=$'\t' read -r PID TITLE; do
  MARK="$DONE_DIR/$PID.done"
  [ -e "$MARK" ] && continue
  echo "[check-research-picked] เจอหัวข้อถูกเลือก: $TITLE"
  TID="pk$(date +%s)$RANDOM"
  cat > /tmp/pk_task.sql <<SQL
INSERT INTO tasks (id, "spaceId", "botId", "threadId", "userId", prompt, status, "createdAt", "updatedAt")
VALUES (
  'cmx$TID',
  '$SPACE',
  '$CHIEF',
  (SELECT "threadId" FROM tasks WHERE "botId"='$CHIEF' ORDER BY "createdAt" DESC LIMIT 1),
  '$USER_ID',
  'พร flip Status เป็น "เลือกแล้ว" แล้วสำหรับหัวข้อ: $TITLE (Notion page: $PID)
ทำตาม SOP HANDOFF_SOP.md ขั้นเลือกแล้ว:
1. สร้างหน้าใน Content Drafts (Status="Phon picked", Date=วันนี้, Topic+Source จากข้อมูลในหน้า Research Topics ต้นทาง รวม Excerpt แนบ score/verdict)
2. archive หน้าใน Research Topics ต้นทาง (ไม่ลบถาวร)
3. dispatch Adduck Writer เขียนบท (บรีฟครบ: หัวข้อ+ผล research+ปกไว้ภายหลัง)
4. หลัง AW จบ: flow ตรวจ Benz Critic ตามปกติ (ทุก 4 ชม. — ไม่ต้องรอ)
5. สรุปสั้นหลังจบขั้น 3',
  'queued', now(), now()
);
SQL
  docker cp /tmp/pk_task.sql rakazo-postgres-1:/tmp/pk_task.sql && \
  docker exec rakazo-postgres-1 psql -U rakazo -d rakazo -f /tmp/pk_task.sql > /dev/null 2>&1 && \
  docker exec rakazo-postgres-1 psql -U rakazo -d rakazo -c "INSERT INTO runs (id, \"spaceId\", \"botId\", \"threadId\", \"taskId\", \"userId\", status, trigger, \"createdAt\", \"updatedAt\") SELECT 'run$TID', '$SPACE', '$CHIEF', \"threadId\", 'cmx$TID', '$USER_ID', 'queued', 'user', now(), now() FROM tasks WHERE id='cmx$TID';" > /dev/null 2>&1
  touch "$MARK"
  echo "[check-research-picked] dispatched ให้ Chief: $TID"
done

# ---- Part B: กัน Chief ทิ้งขั้น 3 — แถว "Phon picked" ค้าง >45 นาที = dispatch AW ตรง ----
AW="cmwj6srhr9p7fpa1ehmbsgd5k"
AW_DONE="/home/lifetofree/hermes-agent/books-batches/.aw-dispatched"
mkdir -p "$AW_DONE"
STALE=$(python3 - <<'PYEOF'
import json, os, urllib.request, datetime
tok = os.environ.get('NOTION_API_KEY') or os.environ.get('NOTION_TOKEN')
req = urllib.request.Request("https://api.notion.com/v1/databases/3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520/query", method='POST',
    data=json.dumps({"page_size":100}).encode(),
    headers={"Authorization":"Bearer "+tok,"Notion-Version":"2022-06-28","Content-Type":"application/json"})
d=json.load(urllib.request.urlopen(req))
now=datetime.datetime.now(datetime.timezone.utc)
out=[]
for p in d.get('results',[]):
    if p.get('archived'): continue
    st=p['properties'].get('Status',{}).get('select')
    if not (st and st['name']=='Phon picked'): continue
    age=(now-datetime.datetime.fromisoformat(p['last_edited_time'].replace('Z','+00:00'))).total_seconds()/60
    if age>45:
        t=''.join(x.get('plain_text','') for x in p['properties'].get('Name',{}).get('title',[]))
        out.append({"id":p['id'],"title":t})
print(json.dumps(out, ensure_ascii=False))
PYEOF
)
echo "$STALE" | python3 -c "
import json,sys
for p in json.load(sys.stdin):
    print(p['id'] + '\t' + p['title'])
" | while IFS=$'\t' read -r PID TITLE; do
  MARK="$AW_DONE/$PID.done"
  [ -e "$MARK" ] && continue
  echo "[check-research-picked] Part B: แถวค้าง >45 นาที dispatch AW ตรง: $TITLE"
  TID="pb$(date +%s)$RANDOM"
  cat > /tmp/pb_task.sql <<SQL
INSERT INTO tasks (id, "spaceId", "botId", "threadId", "userId", prompt, status, "createdAt", "updatedAt")
VALUES (
  'cmx$TID',
  '$SPACE',
  '$AW',
  (SELECT "threadId" FROM tasks WHERE "botId"='$AW' ORDER BY "createdAt" DESC LIMIT 1),
  '$USER_ID',
  'งานเขียนบทใหม่ (auto-rescue: ค้างสถานะ Phon picked เกิน 45 นาที): หัวข้อ "$TITLE"
หน้า Content Drafts: $PID (Topic/Excerpt/ContentID/Slug/Source เติมครบในหน้าแล้ว)
SOP:
1. อ่านข้อมูลจากหน้า drafts นั้น + Source เช็คเพิ่มได้
2. เขียนบทเสียงพร (ห้ามแปลเอกสาร/README เป็นบท — เปลี่ยนมุมเป็นเรื่องของกอง เขียนเสียงคน), รูปแบบ FB ข้อความล้วน ไม่มีตาราง ไม่มี ## ไม่มี em dash, ใส่เฉพาะข้อเท็จจริงที่ตรวจได้
3. พลิกสถานะตาม flow (✍️ AW writing เมื่อเริ่ม → ส่ง Benz Critic ตรวจ — Benz ทุก 4 ชม. ไม่ต้องรอ)
4. อย่าแตะ Site Category / Law-Category (พรเลือกเอง)',
  'queued', now(), now()
);
SQL
  docker cp /tmp/pb_task.sql rakazo-postgres-1:/tmp/pb_task.sql && \
  docker exec rakazo-postgres-1 psql -U rakazo -d rakazo -f /tmp/pb_task.sql > /dev/null 2>&1 && \
  docker exec rakazo-postgres-1 psql -U rakazo -d rakazo -c "INSERT INTO runs (id, \"spaceId\", \"botId\", \"threadId\", \"taskId\", \"userId\", status, trigger, \"createdAt\", \"updatedAt\") SELECT 'run$TID', '$SPACE', '$AW', \"threadId\", 'cmx$TID', '$USER_ID', 'queued', 'user', now(), now() FROM tasks WHERE id='cmx$TID';" > /dev/null 2>&1
  touch "$MARK"
  echo "[check-research-picked] Part B dispatched ให้ AW: $TID"
done
