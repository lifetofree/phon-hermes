#!/usr/bin/env bash
# Erase idle llama-server slot contexts to free the unified KV cache.
# Skips slots that are mid-generation (is_processing=true).
# Usage:
#   llama-clear-slots.sh              -> erase ALL idle slots (manual/hourly mode)
#   llama-clear-slots.sh --if-over N  -> only when pool usage > N%; then erase
#                                        largest idle caches first, stop at <=50%
# 2026-11-17 v2: threshold mode = smart partial clear (keeps small caches for
# prompt reuse; 24/7 usage makes cache reuse valuable, so no blind hourly sweep)
URL="${LLAMA_URL:-http://127.0.0.1:8080}"
THRESH=""
if [ "$1" = "--if-over" ] && [ -n "$2" ]; then THRESH="$2"; fi
export LLAMA_URL THRESH
curl -s --max-time 10 "$URL/slots" | python3 -c "
import sys, json, os, urllib.request
url = os.environ.get(\"LLAMA_URL\", \"http://127.0.0.1:8080\")
thresh = os.environ.get(\"THRESH\", \"\")
TARGET = 50.0  # stop erasing once usage falls to this %
def pool_used(slots):
    u = 0
    for s in slots:
        if s.get(\"is_processing\"):
            u += (s.get(\"n_prompt_tokens\") or 0) + (s.get(\"n_tokens_predicted\") or 0)
        else:
            u += s.get(\"n_prompt_tokens_cache\") or 0
    return u
try:
    slots = json.load(sys.stdin)
except Exception as e:
    print(\"slots parse error:\", e); sys.exit(1)
if not isinstance(slots, list) or not slots:
    print(\"no slots returned (server down or changed API?)\"); sys.exit(1)
n_ctx = max((s.get(\"n_ctx\") or 0) for s in slots) or 1
used = pool_used(slots)
print(f\"pool usage {used}/{n_ctx} tokens (~{used*100.0/n_ctx:.0f}%)\")
if thresh and used * 100.0 / n_ctx <= float(thresh):
    print(f\"under threshold {thresh}% - nothing to do\"); sys.exit(0)
idle = [s for s in slots if not s.get(\"is_processing\")]
for s in [x for x in slots if x.get(\"is_processing\")]:
    print(f\"slot {s.get(chr(105)+chr(100))}: busy, skipped\")
if thresh:
    idle.sort(key=lambda s: s.get(\"n_prompt_tokens_cache\") or 0, reverse=True)
for s in idle:
    if thresh and used * 100.0 / n_ctx <= TARGET:
        print(f\"reached target <= {TARGET:.0f}% - stopping, keeping smaller caches\"); break
    req = urllib.request.Request(f\"{url}/slots/{s.get(chr(105)+chr(100))}?action=erase\", method=\"POST\")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            freed = s.get(\"n_prompt_tokens_cache\") or 0
            used -= freed
            print(f\"slot {s.get(chr(105)+chr(100))}: erased {freed} cached tokens (http {r.status})\")
    except Exception as e:
        print(f\"slot {s.get(chr(105)+chr(100))}: erase FAILED: {e}\")
print(f\"pool usage after: ~{used*100.0/n_ctx:.0f}%\")
"
