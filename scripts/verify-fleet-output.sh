#!/usr/bin/env bash
# verify-fleet-output.sh — Part C: ยืนยันผลงานจริง ไม่เชื่อ status=completed
# หลักการ: ทุก flow = ต้องมี "ผลงานที่จับต้องได้" ภายในเวลาที่กำหนด
#   Flow A: Chief→AW บทความ   = หน้า drafts ต้องออกจาก "Phon picked" ภายใน 75 นาทีหลังสร้าง
#            (AW จะพลิกเป็น ✍️ ทันทีเมื่อเริ่มเขียน — ถ้ายัง Phon picked = dispatch ตายเงียบ → rescue)
#   Flow B: AW เขียนค้าง      = ✍️ AW writing เกิน 120 นาที = แจ้งเตือน (งานยาวปกติ ~30 นาที)
#   Flow C: ปก IG             = แถว Ready ไม่มี Cover Image File เกิน 3 ชม. = แจ้งเตือน (IG ตาย/ติด cache)
# rescue = ยิง task ให้ AW ซ้ำ (idempotent ต่อ 1 หน้า ใน .aw-rescued/) + เขียน alert ไฟล์
LOG=~/rakazo-inbox/fleet-verify.log
RESCUE_DIR=~/hermes-agent/books-batches/.aw-rescued
ALERTS=~/rakazo-inbox/alerts
mkdir -p "$RESCUE_DIR" "$ALERTS"
echo "[$(date '+%F %T')] verify-fleet-output เริ่มรอบตรวจ" >> "$LOG"

python3 - <<'PYEOF' > /tmp/fleet_verify_rows.json
import json, os, urllib.request
tok = os.environ.get('NOTION_API_KEY') or os.environ.get('NOTION_TOKEN')
req = urllib.request.Request("https://api.notion.com/v1/databases/3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520/query", method='POST',
    data=json.dumps({"page_size":100}).encode(),
    headers={"Authorization":"Bearer "+tok,"Notion-Version":"2022-06-28","Content-Type":"application/json"})
d=json.load(urllib.request.urlopen(req))
now=__import__('datetime').datetime.now(__import__('datetime').timezone.utc)
out=[]
for p in d.get('results',[]):
    if p.get('archived'): continue
    st=p['properties'].get('Status',{}).get('select')
    st=st['name'] if st else '—'
    ed=(now-__import__('datetime').datetime.fromisoformat(p['last_edited_time'].replace('Z','+00:00'))).total_seconds()/60
    cr=(now-__import__('datetime').datetime.fromisoformat(p['created_time'].replace('Z','+00:00'))).total_seconds()/60
    nm=''.join(x.get('plain_text','') for x in p['properties'].get('Name',{}).get('title',[]))
    cv=p['properties'].get('Cover Image File',{}).get('rich_text',[])
    out.append({"id":p['id'],"title":nm[:60],"status":st,"idle_min":int(ed),"age_min":int(cr),"has_cover":bool(cv)})
print(json.dumps(out, ensure_ascii=False))
PYEOF

python3 - <<'PYEOF' > /tmp/fleet_verify_actions.txt
import json, os
rows=json.load(open('/tmp/fleet_verify_rows.json'))
for r in rows:
    if r['status']=='Phon picked' and r['age_min']>75 and r['idle_min']>60:
        mark=os.path.expanduser("~/hermes-agent/books-batches/.aw-rescued/"+r['id']+".done")
        if not os.path.exists(mark):
            print("RESCUE\t"+r['id']+"\t"+r['title'])
    elif r['status']=='✍️ AW writing' and r['idle_min']>120:
        print("STALL\t"+r['id']+"\t"+r['title'])
    elif r['status']=='🟦 Ready' and not r['has_cover'] and r['idle_min']>180:
        print("COVER\t"+r['id']+"\t"+r['title'])
PYEOF

while IFS=$'\t' read -r ACT PID TITLE; do
  [ -z "$ACT" ] && continue
  case "$ACT" in
    RESCUE)
      echo "[$(date '+%F %T')] ⛑️ RESCUE: AW ไม่เริ่มเขียน >75 นาที — ยิงซ้ำ: $TITLE" >> "$LOG"
      echo "{\"level\":\"warning\",\"msg\":\"fleet-verify: AW no-op, ยิง AW ซ้ำให้ $TITLE (page $PID)\"}" > "$ALERTS/fleet-verify-aw-rescue.json"
      TID="vc$(date +%s)$RANDOM"
      cat > /tmp/vc_task.sql <<SQL
INSERT INTO tasks (id, "spaceId", "botId", "threadId", "userId", prompt, status, "createdAt", "updatedAt")
VALUES (
  'cmx$TID',
  '47b98329ab2ebec3a6bb65c2ca2e240a',
  'cmwj6srhr9p7fpa1ehmbsgd5k',
  (SELECT "threadId" FROM tasks WHERE "botId"='cmwj6srhr9p7fpa1ehmbsgd5k' ORDER BY "createdAt" DESC LIMIT 1),
  'Y4aTxhNrF9OTEEwLDx9zqqQ0yNYK1wKp',
  '[จาก Hermes fleet-verify — กู้งานอัตโนมัติ] งานเขียนบทที่ได้รับไปก่อนหน้าไม่มีการเขียนเกิดขึ้น (หน้าค้างสถานะ Phon picked เกิน 75 นาที) หัวข้อ: "$TITLE"
หน้า Content Drafts: $PID (Topic/Excerpt/ContentID/Slug/Source ครบในหน้า)
SOP เดิม: อ่านหน้า → เขียนบทเสียงพร (ห้ามแปลเอกสารเป็นบท, FB ข้อความล้วน ไม่มี ## ไม่มี em dash, ใส่เฉพาะข้อเท็จจริงที่ตรวจได้) → พลิกสถานะ ✍️ เมื่อเริ่ม → ส่ง Benz (ทุก 4 ชม. ไม่ต้องรอ) → อย่าแตะ Site Category/Law-Category',
  'queued', now(), now()
);
SQL
      docker cp /tmp/vc_task.sql rakazo-postgres-1:/tmp/vc_task.sql >/dev/null && \
      docker exec -i rakazo-postgres-1 psql -U rakazo -d rakazo -f /tmp/vc_task.sql >/dev/null && \
      docker exec -i rakazo-postgres-1 psql -U rakazo -d rakazo -c "INSERT INTO runs (id, \"spaceId\", \"botId\", \"threadId\", \"taskId\", \"userId\", status, trigger, \"createdAt\", \"updatedAt\") SELECT 'run$TID', \"spaceId\", \"botId\", \"threadId\", 'cmx$TID', \"userId\", 'queued', 'user', now(), now() FROM tasks WHERE id='cmx$TID';" >/dev/null
      touch "$RESCUE_DIR/$PID.done"
      echo "[$(date '+%F %T')] ✓ dispatch AW ซ้ำ task=cmx$TID" >> "$LOG"
      ;;
    STALL)
      echo "[$(date '+%F %T')] ⏳ STALL: AW เขียนค้าง >120 นาที: $TITLE (page $PID) — แจ้งเตือนอย่างเดียว ไม่แตะ" >> "$LOG"
      echo "{\"level\":\"warning\",\"msg\":\"fleet-verify: AW เขียนค้าง >120 นาที: $TITLE (page $PID)\"}" > "$ALERTS/fleet-verify-aw-stall.json"
      ;;
    COVER)
      echo "[$(date '+%F %T')] 🖼️ COVER: แถว Ready ไม่มีปก >3 ชม.: $TITLE (page $PID) — แจ้งเตือนอย่างเดียว" >> "$LOG"
      echo "{\"level\":\"warning\",\"msg\":\"fleet-verify: Ready ไม่มีปก >3 ชม.: $TITLE (page $PID)\"}" > "$ALERTS/fleet-verify-cover.json"
      ;;
  esac
done < /tmp/fleet_verify_actions.txt
echo "[$(date '+%F %T')] จบรอบตรวจ" >> "$LOG"
