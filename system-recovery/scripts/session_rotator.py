#!/usr/bin/env python3
# session-rotator: reset session ของ agent เมื่อบทเข้าสู่สถานะจุดจบงาน (🏁/📥/🟦)
#  + daily fallback เก็บทุกตัว (03:00) — idle-only, archive ไม่ลบ
# ใช้: session_rotator.py watch | daily
import subprocess, json, os, re, sys, datetime, urllib.request

MODE = sys.argv[1] if len(sys.argv) > 1 else "watch"
STATE = "/home/lifetofree/.hermes/cache/session-rotator-state.json"
LOG = "/home/lifetofree/.hermes/cache/session-rotator.log"
TRIGGER = {"🏁": ["agent-7360ca6d", "agent-377d48cc"],      # พร้อมโพสต์ → AW + Critic
           "📥": ["agent-19cd8034", "agent-de2a1c23"],       # รอ copy → IG + QC
           "🟦": ["agent-a9b54854"]}                          # Ready → Copy
DAILY_ALL = ["agent-7360ca6d", "agent-377d48cc", "agent-19cd8034", "agent-de2a1c23",
             "agent-a9b54854", "agent-b24b6bf0", "agent-924f46fd", "agent-7649d72a",
             "agent-ed1b2ac6", "agent-55483392"]

def log(msg):
    with open(LOG, "a") as f:
        f.write(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")

def notion_status():
    env = open(os.path.expanduser("~/.hermes/.env")).read()
    tok = re.search(r'NOTION_API_KEY\s*=\s*["\']?([^"\n]+)', env).group(1).strip()
    H = {"Authorization": f"Bearer {tok}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}
    body = json.dumps({"page_size": 100}).encode()
    r = urllib.request.Request("https://api.notion.com/v1/databases/3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520/query",
                               data=body, headers=H, method="POST")
    data = json.load(urllib.request.urlopen(r, timeout=60))
    out = {}
    for p in data.get("results", []):
        try:
            cid = p["properties"].get("Content ID", {}).get("rich_text", [])
            cid = cid[0]["plain_text"] if cid else p["id"]
            st = p["properties"].get("Status", {}).get("select")
            out[cid] = st["name"] if st else "?"
        except Exception:
            continue
    return out

def container(cmd):
    r = subprocess.run(["docker", "exec", "openbot-real-openbot-1", "sh", "-c", cmd],
                       capture_output=True, text=True, timeout=60)
    return r.stdout.strip(), r.returncode

def agent_idle(aid):
    _, rc = container(f"ps aux | grep 'pi --mode rpc' | grep -v grep | grep -c {aid} | grep -v '^0'")
    return rc != 0

def rotate(aid):
    if not agent_idle(aid):
        return None
    cmd = (
      f"d=$(ls -d /data/.pi/agent/sessions/*{aid}*/ 2>/dev/null | head -1); "
      f'if [ -z "$d" ]; then echo nodir; exit 0; fi; '
      f"a=/data/archive/sessions/{aid[:13]}; mkdir -p $a; "
      f'latest=$(ls -t "$d" 2>/dev/null | head -1); n=0; '
      f'for f in "$d"*.jsonl; do [ -f "$f" ] || continue; cp "$f" "$a/" && n=$((n+1)); done; '
      f'if [ -n "$latest" ] && [ -f "$d$latest" ]; then : > "$d$latest"; fi; '
      f'find "$d" -name "*.jsonl" ! -name "$latest" -delete 2>/dev/null; '
      f'echo "archived=$n truncated=$latest"'
    )
    out, rc = container(cmd)
    if rc == 0:
        log(f"{aid[:13]}: {out}")
        return f"✅ {aid[:13]} ({out})"
    return f"❌ {aid[:13]}: {out[:80]}"

results = []
if MODE == "watch":
    st = {}
    if os.path.exists(STATE):
        st = json.load(open(STATE))
    cur = notion_status()
    to_rotate = set()
    for cid, status in cur.items():
        for emoji, agents in TRIGGER.items():
            if status and status.startswith(emoji) and st.get(cid) != emoji:
                to_rotate.update(agents)
    for a in sorted(to_rotate):
        r = rotate(a)
        if r: results.append(r)
    json.dump(cur, open(STATE, "w"))
elif MODE == "daily":
    for a in DAILY_ALL:
        r = rotate(a)
        if r: results.append(r)
else:
    print("usage: session_rotator.py watch|daily"); sys.exit(1)

results = [r for r in results if r]
if results:
    log(" | ".join(results))
    print(f"🔄 session-rotator ({MODE}): " + " · ".join(results))
