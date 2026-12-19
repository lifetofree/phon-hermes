#!/usr/bin/env python3
"""Drop sweeper (v2 + cascade) — Content Drafts ที่ flip เป็น 'drop' → archive ทั้ง CD และแถวคู่ฝั่ง GP
- หาคู่ด้วย GP property "Source" = URL หน้า CD (copy task กำหนดไว้)
- archive ไม่ลบถาวร (กู้คืนได้) · log ทุกฝั่งที่เก็บ: ~/hermes-agent/drop-sweeper.log
- รันโดย cron 'drop-sweeper' (259c73afd508) ทุกชั่วโมง — เงียบเมื่อไม่มีงาน
- canonical: ~/hermes-agent/scripts/drop_sweeper.py (git-backed) — sync copy ไป ~/.hermes/scripts/ ด้วยทุกครั้งที่แก้
"""
import os, sys, json, re, urllib.request, urllib.error, datetime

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
CD = "3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520"  # Content Drafts
GP = "303df8d8-8d8c-8013-baa1-c2fd25e7c9a5"  # GP-Content (content list ฝั่งเว็บ)
LOG = os.path.expanduser("~/hermes-agent/drop-sweeper.log")

def rq(method, url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=H, method=method)
    return json.load(urllib.request.urlopen(req, timeout=60))

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
lines = []
res = rq("POST", f"https://api.notion.com/v1/databases/{CD}/query",
         {"filter": {"property": "Status", "select": {"equals": "drop"}}, "page_size": 100})
pages = res.get("results", [])
for p in pages:
    cd_id = p["id"]
    cd_url = f"https://www.notion.so/{cd_id.replace('-', '')}"
    title = "".join(t.get("plain_text", "") for t in p.get("properties", {}).get("Name", {}).get("title", [])) or "(ไม่มีชื่อ)"
    rq("PATCH", f"https://api.notion.com/v1/pages/{cd_id}", {"archived": True})
    lines.append(f"{now}  archived CD: {title}  ({cd_id})")
    # cascade: หาคู่ฝั่ง GP ด้วย Draft Link ที่ชี้มาที่หน้า CD (เทียบ id ไร้ขีด)
    cd_key = cd_id.replace("-", "")
    try:
        gres = rq("POST", f"https://api.notion.com/v1/databases/{GP}/query", {"page_size": 100})
        for g in gres.get("results", []):
            dl = (g.get("properties", {}).get("Draft Link", {}) or {}).get("url") or ""
            if dl and cd_key in dl.replace("-", ""):
                gt = "".join(t.get("plain_text", "") for t in g.get("properties", {}).get("Headline", {}).get("title", [])) or "(ไม่มีชื่อ)"
                rq("PATCH", f"https://api.notion.com/v1/pages/{g['id']}", {"archived": True})
                lines.append(f"{now}  archived GP (cascade): {gt}  ({g['id']})")
    except urllib.error.HTTPError as e:
        lines.append(f"{now}  ERROR GP query: {e.code}")

if lines:
    with open(LOG, "a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"archived {len(lines)} รายการ (CD + GP cascade)")

# ---- งานที่ 2: publish-sync — CD 📥 ที่ GP คู่ขึ้น ✅ Published แล้ว → flip CD เป็น ✅ Published (สั่ง owner 15 ธ.ค.) ----
try:
    gps = rq("POST", f"https://api.notion.com/v1/databases/{GP}/query", {"page_size": 100})
    pub_keys = set()
    for g in gps.get("results", []):
        st = (g.get("properties", {}).get("Status", {}) or {}).get("select") or {}
        if st.get("name") == "✅ Published":
            dl = ((g.get("properties", {}).get("Draft Link", {}) or {}).get("url") or "").replace("-", "")
            if dl:
                pub_keys.add(dl)
    cds = rq("POST", f"https://api.notion.com/v1/databases/{CD}/query",
             {"filter": {"property": "Status", "select": {"equals": "📥 รอ copy"}}, "page_size": 100})
    sync_lines = []
    for p in cds.get("results", []):
        key = p["id"].replace("-", "")
        if any(key in k for k in pub_keys):
            t = "".join(t.get("plain_text", "") for t in p.get("properties", {}).get("Name", {}).get("title", [])) or "(ไม่มีชื่อ)"
            rq("PATCH", f"https://api.notion.com/v1/pages/{p['id']}",
               {"properties": {"Status": {"select": {"name": "✅ Published"}}}})
            sync_lines.append(f"{now}  publish-sync flip CD → ✅ Published: {t}  ({p['id']})")
    if sync_lines:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write("\n".join(sync_lines) + "\n")
        print(f"publish-sync flip {len(sync_lines)} แถว")
except urllib.error.HTTPError as e:
    print(f"publish-sync error: {e.code}", file=sys.stderr)

# ---- งานที่ 3: Research Topics — สถานะ 'ตัด' → archive (สั่ง owner 15 ธ.ค.) ----
RT = "427df8d8-8d8c-815e-98d1-e2f3f0bfb8df"
try:
    rts = rq("POST", f"https://api.notion.com/v1/databases/{RT}/query",
             {"filter": {"property": "Status", "select": {"equals": "ตัด"}}, "page_size": 100})
    rt_lines = []
    for r in rts.get("results", []):
        rtitle = ""
        for k, v in r.get("properties", {}).items():
            if v.get("type") == "title":
                rtitle = "".join(t.get("plain_text", "") for t in v.get("title", []))
                break
        rq("PATCH", f"https://api.notion.com/v1/pages/{r['id']}", {"archived": True})
        rt_lines.append(f"{now}  archived RT (ตัด): {rtitle or '(ไม่มีชื่อ)'}  ({r['id']})")
    if rt_lines:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write("\n".join(rt_lines) + "\n")
        print(f"research-ตัด archived {len(rt_lines)} แถว")
except urllib.error.HTTPError as e:
    print(f"research sweep error: {e.code}", file=sys.stderr)
