#!/usr/bin/env bash
# สร้างบอท Rakazo + thread คู่กันในคำสั่งเดียว (กันบั๊ก "Bot is missing its thread" → จอดำ 4 ธ.ค. 2026)
# ใช้: create-rakazo-bot.sh "<ชื่อบอท>" "<คำอธิบาย>" "<สี hex>" [instruction-file]
set -euo pipefail
NAME="${1:?ใส่ชื่อบอท}"; DESC="${2:-}"; COLOR="${3:-#7A5CFF}"; INSF="${4:-}"
SPACE="47b98329ab2ebec3a6bb65c2ca2e240a"; USER="Y4aTxhNrF9OTEEwLDx9zqqQ0yNYK1wKp"
PSQL() { docker exec rakazo-postgres-1 psql -U rakazo -d rakazo -t -A -c "$1"; }

# instruction: จากไฟล์ หรือโคลนจากบอทที่ระบุ "clone:<ชื่อ>"
if [ -n "$INSF" ] && [[ "$INSF" == clone:* ]]; then
  SRC="${INSF#clone:}"
  INS="$(PSQL "SELECT instructions FROM bots WHERE name='$SRC' LIMIT 1")"
  [ -n "$INS" ] || { echo "❌ ไม่พบบอท $SRC"; exit 1; }
elif [ -n "$INSF" ] && [ -f "$INSF" ]; then
  INS="$(cat "$INSF")"
else
  INS="ยังไม่มี instruction — ตั้งทีหลัง"
fi

# escape single quotes
ESC_INS="${INS//\'/\'\'}"; ESC_NAME="${NAME//\'/\'\'}"; ESC_DESC="${DESC//\'/\'\'}"

BID="$(PSQL "INSERT INTO bots (id, \"spaceId\", \"userId\", name, description, instructions, color, \"replyMode\", \"createdAt\", \"updatedAt\") VALUES ('cmx' || substr(md5(random()::text), 1, 17), '$SPACE', '$USER', '$ESC_NAME', '$ESC_DESC', '$ESC_INS', '$COLOR', 'chat', now(), now()) RETURNING id;")"
[ -n "$BID" ] || { echo "❌ INSERT bots ล้ม"; exit 1; }
TID="$(PSQL "INSERT INTO threads (id, \"spaceId\", \"botId\", \"userId\") VALUES ('cmx' || substr(md5(random()::text()), 1, 17) || 'th', '$SPACE', '$BID', '$USER') RETURNING id;")"

# ตรวจ: ห้ามมีบอทไหนไร้ thread (บั๊กจอดำ)
MISSING="$(PSQL "SELECT COUNT(*) FROM bots b LEFT JOIN threads t ON t.\"botId\"=b.id WHERE b.\"archivedAt\" IS NULL AND t.id IS NULL")"
echo "✅ บอท '$NAME' id=$BID thread=$TID"
echo "   บอทไร้ thread ทั้งระบบ = $MISSING (ต้องเป็น 0)"
[ "$MISSING" = "0" ] || { echo "❌ ยังมีบอทไร้ thread!"; exit 1; }
echo "เสร็จ — เพิ่มใน balancer: แก้ tuple list pass 13 ใน ~/.hermes/scripts/verdict-arrival-watch.sh"
