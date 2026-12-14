#!/usr/bin/env python3
"""Drop sweeper — Content Drafts ที่ถูก flip เป็น 'drop' → archive ออกจาก DB (หายจาก list ของพร + ทุก flow)
- นุ่มนวล: archive ไม่ลบถาวร (Notion archived=true) — กู้คืนได้ด้วย unarchive
- log ทุกการ archive: ~/hermes-agent/drop-sweeper.log
- รันโดย cron 'dropsweep01' ทุกชั่วโมง — เงียบเมื่อไม่มีงาน (exit 0 ไม่ส่งอะไร)
"""
import os, sys, json, re, urllib.request, datetime

NOTION_TOKEN = os.environ.get("NOTION_TOKEN") or ""
for p in ("~/.hermes/.env",):
    try:
        txt = open(os.path.expanduser(p), encoding="utf-8").read()
        m = re.search(r'NOTION_API_KEY\s*=\s*["\']?([^"\'\n]+)', txt)
        if m:
            NOTION_TOKEN = m.group(1).strip()
            break
    except OSError:
        pass
if not NOTION_TOKEN:
    print("no token"); sys.exit(1)

H = {"Authorization": f"Bearer {NOTION_TOKEN}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}
DB = "3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520"  # Content Drafts
LOG = os.path.expanduser("~/hermes-agent/drop-sweeper.log")

def rq(method, url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=H, method=method)
    return json.load(urllib.request.urlopen(req, timeout=60))

body = {
    "filter": {"property": "Status", "select": {"equals": "drop"}},
    "page_size": 100,
}
res = rq("POST", f"https://api.notion.com/v1/databases/{DB}/query", body)
pages = res.get("results", [])
if not pages:
    sys.exit(0)

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
lines = []
for p in pages:
    title = "".join(t.get("plain_text", "") for t in p.get("properties", {}).get("Name", {}).get("title", [])) or "(ไม่มีชื่อ)"
    rq("PATCH", f"https://api.notion.com/v1/pages/{p['id']}", {"archived": True})
    lines.append(f"{now}  archived: {title}  ({p['id']})")

with open(LOG, "a", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(f"archived {len(lines)} แถวที่ Status=drop")
