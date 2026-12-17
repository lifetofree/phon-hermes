#!/usr/bin/env python3
# quota-watch v2: สรุปการใช้ quota 24 ชม. (กระชับ ≤ 12 บรรทัด) — no_agent cron
# หมายเหตุ: input ของ pi harness = สะสม session ต่อ record จึงใช้ "output" เป็นตัววัดโควตาหลัก
import subprocess, json, datetime, os, re, urllib.request

def q(sql):
    r = subprocess.run(["docker","exec","openbot-real-openbot-1","python3","-c",sql],
                       capture_output=True, text=True, timeout=60)
    return r.stdout.strip()

SQL = r'''
import sqlite3, json
con = sqlite3.connect('file:/data/.config/OpenBot/openbot.db?mode=ro', uri=True)
rows = con.execute("SELECT agent_id, provider, model, tokens_json FROM agent_usage_records WHERE occurred_at > datetime('now','-24 hours')").fetchall()
out = []
for (aid, prov, m, tj) in rows:
    try: t = json.loads(tj)
    except: t = {}
    i = (t.get('uncachedInput') or 0) + (t.get('cachedInput') or 0) + (t.get('input') or 0)
    o = t.get('output') or 0
    fam = 'gemini' if prov=='antigravity' else ('go' if ('opencode' in (prov or '')+(m or '') or 'big-pickle' in (m or '')) else ('kilo' if 'kilo' in (prov or '')+(m or '') else ('local' if 'local' in (m or '') else (prov or m or '?')[:14])))
    out.append((fam, i, o, aid[:13]))
con.close()
import json as j
print(j.dumps(out))
'''

rows = json.loads(q(SQL) or "[]")
fam = {}
for f, i, o, aid in rows:
    d = fam.setdefault(f, [0,0,0])
    d[0]+=1; d[1]+=i; d[2]+=o

def fmt(n): return f"{n:,}"
lines = [f"📊 quota-watch 24ชม. — {datetime.datetime.now().strftime('%d/%m %H:%M')}"]
alerts = []
g = fam.get('gemini', [0,0,0])
ok = "✅" if g[0] <= 60 and g[2] <= 300_000 else "⚠️"
lines.append(f"{ok} Gemini(QC): {g[0]} calls · out {fmt(g[2])}")
if g[0] > 60 or g[2] > 300_000: alerts.append(f"Gemini โหลดสูง ({g[0]} calls / out {fmt(g[2])})")
go = fam.get('go', [0,0,0])
ok = "✅" if go[2] <= 800_000 else "⚠️"
lines.append(f"{ok} Go(OpenCode): {go[0]} calls · out {fmt(go[2])}")
if go[2] > 800_000: alerts.append(f"Go เผาแรง (out {fmt(go[2])}) — รอบบิลใกล้ตัด")
lo = fam.get('local', [0,0,0])
lines.append(f"✅ local Qwen4: {lo[0]} calls · out {fmt(lo[2])} (ฟรี)")
ki = fam.get('kilo', [0,0,0])
if ki[0]: lines.append(f"✅ Kilo: {ki[0]} calls · out {fmt(ki[2])}")
# call ใหญ่สุดวันนี้ (ชี้ session ที่บวม)
if rows:
    top = max(rows, key=lambda r: r[1])
    lines.append(f"🔎 call ใหญ่สุดวันนี้: {top[3]} · in {fmt(top[1])}")
# balances (OpenRouter — API สาธารณะที่มี key; Kilo/OpenBot credits ไม่มี API สาธารณะ ดูใน UI)
try:
    m = re.search(r'OPENROUTER_API_KEY\s*=\s*["\']?(sk-or-[^\s"\']+)', open(os.path.expanduser("~/.hermes/.env"), encoding="utf-8", errors="ignore").read())
    if m:
        req = urllib.request.Request("https://openrouter.ai/api/v1/credits", headers={"Authorization": "Bearer " + m.group(1)})
        d = json.loads(urllib.request.urlopen(req, timeout=20).read()).get("data", {})
        bal = round(d.get("total_credits", 0) - d.get("total_usage", 0), 2)
        ok = "✅" if bal >= 5 else "⚠️"
        lines.append(f"{ok} แต้ม: OpenRouter เหลือ ${bal} (Kilo/OpenBot credits ดูใน UI)")
        if bal < 5:
            alerts.append(f"OpenRouter เหลือ ${bal} — เติมเงิน")
    else:
        lines.append("ℹ️ balances: ไม่เจอ OPENROUTER_API_KEY ใน env")
except Exception as e:
    lines.append(f"ℹ️ balances: fetch fail ({str(e)[:40]})")

if alerts:
    lines.insert(1, "🚨 " + " · ".join(alerts))
print("\n".join(lines))
