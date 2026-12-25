#!/usr/bin/env python3
"""rt_archive_on_cd — CD ถูกสร้าง = archive แถว RT ต้นทางทันที (สั่งเจ้าของ 25 ธ.ค.)
ทุก CD หน้าแปะ "RTต้นทาง: https://notion.so/<id>" ใน property Topic → ดึง id → ถ้าแถว RT ยัง active + Status=เลือกแล้ว → archive
รัน incremental: เช็คเฉพาะ CD ที่สร้างตั้งแต่รอบที่แล้ว (state ~/.hermes/cache/rt-archive-cd-state.json)
log: ~/.hermes/cache/rt-archive-on-cd.log
"""
import json, os, re, sys, time, urllib.request

CD = "3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520"
STATE_F = "/home/lifetofree/.hermes/cache/rt-archive-cd-state.json"
LOG_F = "/home/lifetofree/.hermes/cache/rt-archive-on-cd.log"
H = {"Authorization": "", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}
for line in open("/home/lifetofree/.hermes/.env", encoding="utf-8"):
    if line.startswith("NOTION_API_KEY="):
        H["Authorization"] = "Bearer " + line.split("=", 1)[1].strip().strip('"')

def log(msg):
    line = f"[{time.strftime('%Y-%m-%d %H:%M')}] {msg}"
    print(line, flush=True)
    with open(LOG_F, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def api(url, body=None, method="GET"):
    req = urllib.request.Request("https://api.notion.com/v1" + url,
                                 json.dumps(body).encode() if body is not None else None,
                                 H, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=60).read())

def hexid(s):
    return re.sub(r"[^0-9a-f]", "", s.lower())

def main():
    state = json.load(open(STATE_F)) if os.path.exists(STATE_F) else {}
    since = state.get("last_cd_check")
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    if not since:
        json.dump({"last_cd_check": now}, open(STATE_F, "w"))
        log("รอบแรก — baseline (ไม่ยุ่งของเก่า)")
        return
    rows, cursor = [], None
    while True:
        body = {"page_size": 100, "sorts": [{"timestamp": "created_time", "direction": "ascending"}],
                "filter": {"timestamp": "created_time", "created_time": {"on_or_after": since}}}
        if cursor:
            body["start_cursor"] = cursor
        r = api(f"/databases/{CD}/query", body, "POST")
        rows.extend(r.get("results", []))
        if not r.get("has_more"):
            break
        cursor = r.get("next_cursor")
    if not rows:
        json.dump({"last_cd_check": now}, open(STATE_F, "w"))
        log("ไม่มี CD ใหม่")
        return
    log(f"CD ใหม่ {len(rows)} หน้า (ตั้งแต่ {since[:16]})")
    killed = 0
    for row in rows:
        topic = "".join(x.get("plain_text", "") for x in row.get("properties", {}).get("Topic", {}).get("rich_text", []))
        m = re.search(r"([0-9a-f]{32})", hexid(topic))
        if not m:
            continue
        rt_id = m.group(1)
        try:
            pg = api(f"/pages/{rt_id}")
        except Exception as e:
            log(f"  RT {rt_id[:8]} lookup fail: {str(e)[:50]}")
            continue
        if pg.get("archived"):
            continue
        st = pg.get("properties", {}).get("Status", {}).get("select", {})
        st_name = st.get("name", "") if st else ""
        if st_name != "เลือกแล้ว":
            log(f"  RT {rt_id[:8]} สถานะ '{st_name or '?'}' — ข้าม (ไม่ใช่ เลือกแล้ว)")
            continue
        t = "".join(x.get("plain_text", "") for x in pg.get("properties", {}).get("Name", {}).get("title", []))[:60]
        api(f"/pages/{rt_id}", {"archived": True}, "PATCH")
        killed += 1
        log(f"  🗑 archive RT: {t} (CD {row['id'][:8]} สร้างแล้ว)")
        time.sleep(0.3)
    state["last_cd_check"] = now
    json.dump({"last_cd_check": now}, open(STATE_F, "w"))
    log(f"จบรอบ — archive {killed} แถว")

if __name__ == "__main__":
    main()
