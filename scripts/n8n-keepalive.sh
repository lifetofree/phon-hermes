#!/usr/bin/env bash
# n8n-keepalive.sh — restart n8n ทุก 8 ชม. (scheduler ของ n8n ตายเงียบทุก ~10-13 ชม. พิสูจน์ 30 พ.ย.-1 ธ.ค. 2026)
# restart → รอ healthz → บันทึก execution count ก่อน/หลังลง log
LOG=~/rakazo-inbox/n8n-restart.log
DB=/tmp/n8n_keepalive.sqlite
COUNT_BEFORE=""
docker cp n8n:/home/node/.n8n/database.sqlite "$DB" >/dev/null 2>&1 && \
  COUNT_BEFORE=$(sqlite3 "$DB" "SELECT count(*) FROM execution_entity;" 2>/dev/null)
echo "[$(date '+%F %T')] restart n8n (executions ก่อนหน้า: ${COUNT_BEFORE:-?})" >> "$LOG"
docker restart n8n >/dev/null 2>&1
for i in $(seq 1 12); do
  sleep 5
  CODE=$(curl -s --max-time 4 -o /dev/null -w "%{http_code}" http://127.0.0.1:5678/healthz 2>/dev/null)
  [ "$CODE" = "200" ] && break
done
sleep 30
docker cp n8n:/home/node/.n8n/database.sqlite "$DB" >/dev/null 2>&1
COUNT_AFTER=$(sqlite3 "$DB" "SELECT count(*) FROM execution_entity;" 2>/dev/null)
echo "[$(date '+%F %T')] healthz=$CODE executions หลัง: ${COUNT_AFTER:-?}" >> "$LOG"
if [ "$CODE" != "200" ]; then
  echo "{\"level\":\"error\",\"msg\":\"n8n keepalive: healthz=$CODE หลัง restart\"}" > ~/rakazo-inbox/alerts/n8n-keepalive-fail.json
fi
