#!/usr/bin/env bash
# revert-fleet-chain-glm.sh — คืนค่า fleet-chain หลัง GLM Start Plan หมดอายุ (จันทร์ 08:00)
# สร้างโดย Hermes 28 พ.ย. 2026 ตามคำสั่งพร (เผา token ฟรีช่วง weekend build)
set -u
DB=~/.9router/db/data.sqlite

sqlite3 "$DB" "UPDATE combos SET models='[\"ag/gemini-4-hydrogen\",\"minimax-api/MiniMax-M3.1-Flash\",\"kilo-api/anthropic/claude-opus-5.5\",\"glm-api/glm-5.3-flash\",\"local-gemma//home/lifetofree/models/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf\"]', \"updatedAt\"=strftime('%Y-%m-%dT%H:%M:%S','now')||'.000Z' WHERE name='fleet-chain';"
sqlite3 "$DB" "UPDATE providerConnections SET isActive=0, \"updatedAt\"=strftime('%Y-%m-%dT%H:%M:%S','now')||'.000Z' WHERE name='glm-api-key';"
docker restart 9router >/dev/null 2>&1
sleep 8

KEY=$(sqlite3 "$DB" "SELECT key FROM apiKeys WHERE name='rakazo-fleet-v2'")
ROUTED=$(curl -s --max-time 90 http://127.0.0.1:20128/v1/chat/completions \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"model":"fleet-chain","messages":[{"role":"user","content":"reply only: OK"}],"max_tokens":10,"stream":false}' \
  | python3 -c "import json,sys;print(json.loads(sys.stdin.read()).get('model','?'))" 2>/dev/null)

echo "คืนค่า fleet-chain แล้ว (Start Plan หมดอายุ 08:00):"
echo "- โซ่: ag/gemini-4-hydrogen (3.8-flash เกษียณ 30 พ.ย. ตาม docs Antigravity) → minimax → kilo/claude → glm (disabled) → gemma local"
echo "- ทดสอบ route: $ROUTED"
case "$ROUTED" in
  glm*) echo "⚠️ ยัง route ไป glm — ตรวจซ้ำด้วยมือ"; exit 1;;
  *)    echo "✓ ปกติ"; exit 0;;
esac
