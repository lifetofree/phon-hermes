#!/usr/bin/env python3
"""รายงาน usage ประจำวัน — token เมื่อวานแยกตามโมเดล + ยอด OpenRouter (no_agent cron 08:00)."""
import json, os, re, subprocess, urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone

yesterday = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")
agg = defaultdict(lambda: [0, 0])
inner = f"""
import sqlite3, json
from collections import defaultdict
from datetime import datetime, timedelta, timezone
y = (datetime.now(timezone.utc) - timedelta(days=1)).strftime('%Y-%m-%d')
con = sqlite3.connect('file:/data/.config/OpenBot/openbot.db?mode=ro', uri=True)
cur = con.cursor()
agg = defaultdict(lambda: [0,0])
for model, tj in cur.execute("SELECT model, tokens_json FROM agent_usage_records WHERE occurred_at LIKE ?", (y+'%',)):
    try:
        t = json.loads(tj) if tj else {{}}
    except Exception:
        t = {{}}
    a = agg[model]
    a[0] += t.get('output',0) or 0
    a[1] += 1
import json as j
print(j.dumps(dict(agg)))
"""
try:
    r = subprocess.run(["docker","exec","openbot-real-openbot-1","python3","-c",inner],
                       capture_output=True, text=True, timeout=60)
    agg = json.loads(r.stdout or "{}")
except Exception as e:
    print(f"db read fail: {e}")

lines = [f"📊 สรุป token เมื่อวาน ({yesterday})"]
tot = 0
for m, a in sorted(agg.items(), key=lambda x: -x[1][0]):
    out, calls = a[0], a[1]
    if out > 0:
        lines.append(f"• {m.split('/')[-1][:30]}: {out:,} out / {calls} calls")
        tot += out
lines.append(f"• รวม output: {tot:,} tokens")
if not agg:
    lines.append("• (ไม่มีการเรียกใช้)")

try:
    env = open(os.path.expanduser("~/.hermes/.env")).read()
    key = re.search(r"OPENROUTER_API_KEY\s*=\s*[\"']?([^\"'\s]+)", env).group(1)
    req = urllib.request.Request("https://openrouter.ai/api/v1/credits", headers={"Authorization": f"Bearer {key}"})
    d = json.load(urllib.request.urlopen(req, timeout=30))["data"]
    lines.append(f"💰 OpenRouter: เหลือ ${d['total_credits'] - d['total_usage']:.2f} (จาก ${d['total_credits']:.2f})")
except Exception:
    pass

print("\n".join(lines))
