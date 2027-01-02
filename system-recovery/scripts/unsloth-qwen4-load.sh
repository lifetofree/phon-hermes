#!/bin/bash
# Auto-load Qwen4-35B into Unsloth Studio after boot (oneshot unit).
# Waits for studio HTTP, then issues the load request. Fire-and-forget:
# the load itself takes 1-4 min (31.8 GB); check with
# GET /api/inference/loaded-models (want "loaded":true).
KEY=$(cat /home/lifetofree/.unsloth/studio/auth/hermes_api_key)
for i in $(seq 1 36); do
  CODE=$(curl -s -o /dev/null -w "%{http_code}" -m 5 http://127.0.0.1:8081/ 2>/dev/null)
  [ "$CODE" = "200" ] && break
  sleep 5
done
curl -s -m 60 -X POST \
  -H "Authorization: Bearer $KEY" \
  -H "Content-Type: application/json" \
  -d '{"model_path":"/home/lifetofree/models/qwen4-35b/UD-Q3_K_XL_UD35/UD-Q3_K_XL","max_seq_length": 117248}' \
  http://127.0.0.1:8081/api/inference/load \
  > /home/lifetofree/.hermes/cache/unsloth-qwen4-load.log 2>&1
echo "load requested at $(date)"
