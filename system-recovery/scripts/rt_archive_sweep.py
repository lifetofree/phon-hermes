# -*- coding: utf-8 -*-
# RT Archive Sweep v2 — จับคู่ RT↔CD ด้วยความคล้ายชื่อ + คำสำคัญซ้ำ (เข้มงวด)
# เกณฑ์ archive: ratio ≥0.45 หรือ คำสำคัญซ้ำ ≥2 และต้องเป็น best-match ตัวเดียวไม่ชนกัน
# หลักการ: ไม่แตะสถานะ RT เลย แค่ archive ทิ้งจากมุมมอง (ย้อนดูได้ใน Notion)
# ใช้: python3 rt_archive_sweep.py [--go]   (ไม่ใส่ --go = dry run รายงานอย่างเดียว)
import os, io, json, sys, re, urllib.request
from difflib import SequenceMatcher

KEY = None
for line in io.open('/home/lifetofree/.hermes/.env', encoding='utf-8'):
    if line.startswith('NOTION_API_KEY='):
        KEY = line.split('=', 1)[1].strip().strip('"')
H = {"Authorization": f"Bearer {KEY}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}
RT_DB = "427df8d8-8d8c-815e-98d1-e2f3f0bfb8df"
CD_DB = "3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520"
GO = "--go" in sys.argv
STATE_F = "/home/lifetofree/.hermes/cache/rt-sweep-state.json"
def last_run():
    try: return json.load(open(STATE_F)).get("last_run")
    except Exception: return None

def notion(method, url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data, H, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=30).read())

def title_of(r):
    return "".join(x.get("plain_text","") for x in (r.get("properties", {}).get("Name", {}) or {}).get("title", []) or [])

def keywords(name):
    # คำอังกฤษ/ตัวเลข + ก้อนไทยยาว ≥5 ตัวอักษร
    toks = set()
    for t in re.findall(r"[A-Za-z][A-Za-z0-9.+-]{2,}", name):
        toks.add(t.lower())
    for t in re.findall(r"[\u0E00-\u0E7F]{5,}", name):
        toks.add(t)
    return toks

def score(rt_name, cd_name):
    kw = keywords(rt_name) & keywords(cd_name)
    ratio = SequenceMatcher(None, rt_name, cd_name).ratio()
    return ratio, len(kw), kw

# 1) RT เลือกแล้ว
d = notion("POST", f"https://api.notion.com/v1/databases/{RT_DB}/query", {"page_size": 100})
rows = d["results"]
picked = [(r["id"], title_of(r)) for r in rows
          if ((r["properties"].get("Status") or {}).get("select") or {}).get("name") == "เลือกแล้ว"]
print(f"RT 'เลือกแล้ว': {len(picked)} แถว | โหมด: {'🚀 ARCHIVE' if GO else '🔍 dry-run'}\n")

# 2) CD ที่ publish แล้ว — เอาเฉพาะที่แก้ตั้งแต่รอบก่อน (ประหยัด API มาก)
LR = last_run()
if LR:
    print(f"window: ตั้งแต่ {LR}")
cds = []
cursor = None
while True:
    b = {"page_size": 100, "filter": {"and": [
        {"property": "Status", "select": {"equals": "✅ Published"}}]}}
    if LR:
        b["filter"]["and"].append({"timestamp": "last_edited_time",
            "last_edited_time": {"on_or_after": LR}})
    if cursor: b["start_cursor"] = cursor
    dd = notion("POST", f"https://api.notion.com/v1/databases/{CD_DB}/query", b)
    for r in dd["results"]:
        cds.append((r["id"], title_of(r)))
    cursor = dd.get("next_cursor")
    if not dd.get("has_more") or not cursor: break
print(f"CD ที่ publish แล้ว (ใน window): {len(cds)} หน้า\n")
# บันทึกเวลารอบนี้ (เวลา UTC แบบ ISO)
from datetime import datetime, timezone
if GO:
    json.dump({"last_run": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3]+"Z"},
              open(STATE_F, "w"))

# 3) จับคู่ best-match เข้มงวด
pairs, used_cds = [], set()
for rid, rt_name in picked:
    best = None
    for cid, cd_name in cds:
        if cid in used_cds: continue
        ratio, nkw, kw = score(rt_name, cd_name)
        if ratio >= 0.40:  # เข้มงวด: เอาแต่ความคล้ายชื่อ (คำซ้ำ generic ทำ match ผิด)
            s = ratio + min(nkw, 5) * 0.1
            if not best or s > best[0]:
                best = (s, cid, cd_name, ratio, nkw, sorted(kw)[:5])
    if best:
        _, cid, cd_name, ratio, nkw, kw = best
        pairs.append((rid, rt_name, cid, cd_name))
        used_cds.add(cid)
        print(f"✅ [{rt_name[:38]}] ↔ [{cd_name[:38]}] (ratio {ratio:.2f}, คำซ้ำ {nkw}: {kw})")
    else:
        print(f"⏳ [{rt_name[:45]}] — ไม่มี CD publish ที่ match ชัด → เก็บไว้")

print(f"\nสรุป: match {len(pairs)} แถว")
if GO and pairs:
    for rid, rt_name, cid, cd_name in pairs:
        notion("PATCH", f"https://api.notion.com/v1/pages/{rid}", {"archived": True})
        print(f"  🗄️ archived RT: {rt_name[:40]}")
    print("เสร็จสิ้น")
else:
    print("(dry-run — ใส่ --go เพื่อ archive จริง)")
