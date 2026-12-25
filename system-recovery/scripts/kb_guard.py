#!/usr/bin/env python3
"""kb_guard — รั้วอัตโนมัติกันข่าวดันเข้า Knowledge Base (สั่งเจ้าของ 25 ธ.ค.)
ทุก 10 นาที: query แถว KB ที่เกิด/แก้ตั้งแต่รอบที่แล้ว → เจอ Source = ลิงก์ Notion (CD/RT/GP = ลายเซ็นข่าวจากสายผลิต) → archive ทันที
แถวที่มี Source ภายนอกจริง (docs/blog ค่าย) หรือไม่มี Source = ไม่แตะ
state: ~/.hermes/cache/kb-guard-state.json · log: ~/.hermes/cache/kb-guard.log
"""
import json, os, time, urllib.request

KB = "3c9df8d8-8d8c-81ac-ba5e-fa129e493638"
STATE_F = "/home/lifetofree/.hermes/cache/kb-guard-state.json"
H = {"Authorization": "", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}
for line in open("/home/lifetofree/.hermes/.env", encoding="utf-8"):
    if line.startswith("NOTION_API_KEY="):
        H["Authorization"] = "Bearer " + line.split("=", 1)[1].strip().strip('"')

def api(url, body=None, method="GET"):
    req = urllib.request.Request("https://api.notion.com/v1" + url,
                                 json.dumps(body).encode() if body is not None else None,
                                 H, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=60).read())

def main():
    state = json.load(open(STATE_F)) if os.path.exists(STATE_F) else {}
    since = state.get("last_run")
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    if not since:
        json.dump({"last_run": now}, open(STATE_F, "w"))
        print(f"[{time.strftime('%H:%M')}] รอบแรก — ตั้ง baseline {now} (ไม่ยุ่งของเก่า)")
        return
    rows, cursor = [], None
    while True:
        body = {"page_size": 100, "sorts": [{"timestamp": "last_edited_time", "direction": "ascending"}]}
        if cursor:
            body["start_cursor"] = cursor
        else:
            body["filter"] = {"timestamp": "last_edited_time", "last_edited_time": {"on_or_after": since}}
        r = api(f"/databases/{KB}/query", body, "POST")
        rows.extend(r.get("results", []))
        if not r.get("has_more"):
            break
        cursor = r.get("next_cursor")

    killed = 0
    for row in rows:
        if row.get("archived"):
            continue
        src = row.get("properties", {}).get("Source", {}).get("url") or ""
        if "notion.so" in src or "app.notion.com" in src:
            title = ""
            for k, v in row.get("properties", {}).items():
                if v.get("type") == "title":
                    title = "".join(x.get("plain_text", "") for x in v.get("title", []))[:60]
            api(f"/pages/{row['id']}", {"archived": True}, "PATCH")
            killed += 1
            print(f"[{time.strftime('%H:%M')}] 🗑 archive ข่าวหลุด KB: {title}")
            time.sleep(0.3)
    state["last_run"] = now
    json.dump({"last_run": now, "archived_total": state.get("archived_total", 0) + killed}, open(STATE_F, "w"))
    if not killed:
        print(f"[{time.strftime('%H:%M')}] สะอาด — ไม่มีข่าวหลุด (ตรวจ {len(rows)} แถวใหม่)")

if __name__ == "__main__":
    main()
