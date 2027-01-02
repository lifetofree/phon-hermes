#!/usr/bin/env bash
# restore-qwen-ud35.sh — หลังบูต: รอ GPU -> เปิด studio -> โหลด UD3.5 ctx 131072 -> ทดสอบ
# เขียนสถานะที่ ~/.hermes/cache/ud35-restore.status ให้ KhaoKlong อ่านตอนตื่น
set -u
LOG="$HOME/.hermes/cache/ud35-restore.log"
STATUS="$HOME/.hermes/cache/ud35-restore.status"
KEY=$(grep 'api_key:' "$HOME/.hermes/config.yaml" | head -1 | sed 's/.*api_key:[[:space:]]*//')
echo "=== restore start $(date '+%F %T') ===" >> "$LOG"

ok(){ echo "OK $(date '+%F %T') $1" > "$STATUS"; echo "$1" >> "$LOG"; }
fail(){ echo "FAIL $(date '+%F %T') $1" > "$STATUS"; echo "FAIL: $1" >> "$LOG"; }

# 1) รอ GPU ทั้งสองกลับมา (สูงสุด 10 นาที)
for i in $(seq 1 60); do
  N=$(nvidia-smi --list-gpus 2>/dev/null | wc -l)
  [ "$N" -ge 2 ] && break
  sleep 10
done
N=$(nvidia-smi --list-gpus 2>/dev/null | wc -l)
if [ "$N" -lt 2 ]; then fail "GPU เห็นแค่ $N ตัว หลังรอ 10 นาที"; exit 1; fi
echo "GPU ครบ $N ตัว" >> "$LOG"

# 2) เปิด studio + รอ :8081 (สูงสุด 5 นาที)
systemctl --user start unsloth-studio.service
for i in $(seq 1 30); do
  curl -s -o /dev/null --max-time 5 http://127.0.0.1:8081/ && break
  sleep 10
done
curl -s -o /dev/null --max-time 5 http://127.0.0.1:8081/ || { fail "studio :8081 ไม่ตอบ"; exit 1; }
echo "studio ตอบแล้ว" >> "$LOG"

# 3) โหลด UD3.5 ctx 131072 (ครั้งเดียว ไม่วน — ถ้า 409 รอ 120 วิ แล้วลองอีกครั้งเดียว)
for TRY in 1 2; do
  CODE=$(curl -s -o /tmp/ud35-load-resp.json -w '%{http_code}' -X POST http://127.0.0.1:8081/api/inference/load \
    -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
    -d '{"model_path":"/home/lifetofree/models/qwen4-35b/UD-Q3_K_XL_UD35/UD-Q3_K_XL","max_seq_length":131072,"mmproj_path":"/home/lifetofree/models/qwen4-35b/mmproj-F16.gguf"}' --max-time 300)
  echo "load try$TRY = $CODE" >> "$LOG"
  [ "$CODE" = "200" ] && break
  [ "$CODE" = "409" ] && sleep 120
done
[ "$CODE" = "200" ] || { fail "load ไม่สำเร็จ code=$CODE"; exit 1; }

# 4) รอ worker UD35 (สูงสุด 10 นาที) + inference ทดสอบ
for i in $(seq 1 60); do
  P=$(ps aux | grep llama-server | grep -v grep | awk '{print $2}' | head -1)
  if [ -n "$P" ] && tr '\0' ' ' < "/proc/$P/cmdline" 2>/dev/null | grep -q UD35; then
    break
  fi
  sleep 10
done
P=$(ps aux | grep llama-server | grep -v grep | awk '{print $2}' | head -1)
CTX=$(tr '\0' ' ' < "/proc/$P/cmdline" 2>/dev/null | grep -oE '\-c [0-9]+' | awk '{print $2}')
echo "worker pid $P ctx $CTX" >> "$LOG"
sleep 10
RESP=$(curl -s --max-time 300 http://127.0.0.1:8081/v1/chat/completions \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"model":"UD-Q3_K_XL","messages":[{"role":"user","content":"พิมพ์คำเดียวว่า พร้อม"}],"max_tokens":80}')
echo "$RESP" | grep -q '"choices"' && ok "UD3.5 พร้อม pid=$P ctx=$CTX inference ผ่าน" || fail "inference ไม่ผ่าน: $(echo "$RESP" | head -c 120)"
