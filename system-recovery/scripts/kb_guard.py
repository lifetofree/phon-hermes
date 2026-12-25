#!/usr/bin/env python3
"""kb_guard — รั้วอัตโนมัติกันข่าวดันเข้า Knowledge Base (สั่งเจ้าของ 25 ธ.ค.)
ทุก 10 นาที: query แถว KB ที่เกิด/แก้ตั้งแต่รอบที่แล้ว → เจอ Source = ลิงก์ Notion (CD/RT/GP = ลายเซ็นข่าวจากสายผลิต) → archive ทันที
แถวที่มี Source ภายนอกจริง (docs/blog ค่าย) หรือไม่มี Source = ไม่แตะ
state: ~/.hermes/cache/kb-guard-state.json · log: ~/.hermes/cache/kb-guard.log
"""
import calendar, json, os, time, urllib.request

KB = "3c9df8d8-8d8c-81ac-ba5e-fa129e493638"
GP_DB = "303df8d8-8d8c-8013-baa1-c2fd25e7c9a5"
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

    # --- GP guard: แถว 🟨 Drafting = ขยะซ้ำจาก copy routine (GP สร้างทางเดียว = Ready) → เกิน 30 นาที archive ---
    gp_rows, gcursor = [], None
    while True:
        body = {"page_size": 100}
        if gcursor: body["start_cursor"] = gcursor
        r = api(f"/databases/303df8d8-8d8c-8013-baa1-c2fd25e7c9a5/query",
                {"filter": {"property": "Status", "select": {"equals": "🟨 Drafting"}}, "page_size": 100}, "POST")
        gp_rows.extend(r.get("results", []))
        if not r.get("has_more"):
            break
        gcursor = r.get("next_cursor")
    gp_killed = 0
    for row in gp_rows:
        created = row.get("created_time", "").replace("T", " ").split(".")[0]  # ตัด .000 มิลลิวินาที — strptime %S ตายเงียบถ้าไม่ตัด
        try:
            ct = calendar.timegm(time.strptime(created, "%Y-%m-%d %H:%M:%S"))  # Notion ให้ UTC — ห้าม mktime (อ่านเป็น local = อายุบวม 7 ชม.)
            age_min = (time.time() - ct) / 60
        except ValueError:
            print(f"[{time.strftime('%H:%M')}] ⚠️ parse created_time fail: {row.get('created_time')!r}")
            continue
        if age_min < 30:
            continue  # ให้ flow ที่กำลังวิ่งมีเวลาจบก่อน
        t = "".join(x.get("plain_text", "") for x in row.get("properties", {}).get("Headline", {}).get("title", []))[:60]
        api(f"/pages/{row['id']}", {"archived": True}, "PATCH")
        gp_killed += 1
        print(f"[{time.strftime('%H:%M')}] 🗑 GP Drafting ซ้ำ ({age_min:.0f} นาที): {t}")
        time.sleep(0.3)
    if gp_killed:
        state["gp_drafting_archived"] = state.get("gp_drafting_archived", 0) + gp_killed
        json.dump(state, open(STATE_F, "w"))
    elif gp_rows:
        print(f"[{time.strftime('%H:%M')}] GP Drafting {len(gp_rows)} แถว — ยังอายุน้อย รอรอบหน้า")

    # --- GP dedupe net [25 ธ.ค. 2026, owner อนุมัติ]: แถวซ้ำ ContentID (ตัวไหนก็ตามที่สร้าง) → เก็บตัวดีที่สุด 1 แถว archive ที่เหลือ ---
    dup_rows, dcursor = [], None
    while True:
        body = {"page_size": 100}
        if dcursor:
            body["start_cursor"] = dcursor
        else:
            body["filter"] = {"timestamp": "created_time", "created_time": {"on_or_after": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 7 * 86400))}}
        r = api(f"/databases/{GP_DB}/query", body, "POST")
        dup_rows.extend(r.get("results", []))
        if not r.get("has_more"):
            break
        dcursor = r.get("next_cursor")
    groups = {}
    for row in dup_rows:
        if row.get("archived"):
            continue
        p = row.get("properties", {}).get("ContentID", {})
        cid = "".join(x.get("plain_text", "") for x in p.get("rich_text", [])) if p.get("type") == "rich_text" else ""
        if cid:
            groups.setdefault(cid, []).append(row)
    dup_killed = 0
    for cid, g in sorted(groups.items()):
        if len(g) < 2 or dup_killed >= 10:
            continue
        def _rank(row):
            st = ((row.get("properties", {}).get("Status", {}) or {}).get("select") or {}).get("name", "")
            return (0 if st != "🟨 Drafting" else 1, row.get("created_time", ""))  # เก็บ: ไม่ Drafting มาก่อน → เก่ามาก่อน
        g_sorted = sorted(g, key=_rank)
        keep = g_sorted[0]
        for row in g_sorted[1:]:
            t = "".join(x.get("plain_text", "") for x in row.get("properties", {}).get("Headline", {}).get("title", []))[:50]
            api(f"/pages/{row['id']}", {"archived": True}, "PATCH")
            dup_killed += 1
            print(f"[{time.strftime('%H:%M')}] 🗑 GP ซ้ำ ContentID={cid[:30]}: archive [{t}] (เก็บแถว {keep.get('id', '')[:8]})")
            time.sleep(0.3)
    if dup_killed:
        state["gp_dupe_archived"] = state.get("gp_dupe_archived", 0) + dup_killed
        json.dump(state, open(STATE_F, "w"))
    else:
        print(f"[{time.strftime('%H:%M')}] GP dedupe: สแกน {len(dup_rows)} แถว 7 วันล่าสุด — ไม่มี ContentID ซ้ำ")

if __name__ == "__main__":
    main()
