#!/usr/bin/env python3
"""copy_watcher — ปิดช่องว่าง: 📥 + ปกเกิดแล้ว (QC PASS) แต่ copy ไม่ยิงต่อ (owner 21 ธ.ค.)
เกณฑ์: หน้า CD สถานะ 📥 รอ copy + ปกไฟล์ใน container อายุ >= 8 นาที (QC ใช้ ~4 นาที) + ยังไม่เคยยิง → ยิง content-copy webhook
ใช้: python3 copy_watcher.py [--test]   (--test = รายงานอย่างเดียว ไม่ยิง)
"""
import json, os, re, subprocess, sys, time, urllib.request

AUTH = "/home/lifetofree/.hermes/cache/crosspost-state.json"
SECRETS = "/home/lifetofree/.hermes/secrets/phon-hermes-webhooks.json"
STATE_F = "/home/lifetofree/.hermes/cache/copy-watcher-state.json"
CD_DB = "3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520"
GP_DB = "303df8d8-8d8c-8013-baa1-c2fd25e7c9a5"
CONTAINER = "openbot-real-openbot-1"
MIN_AGE_SEC = 480  # 8 นาที

def gp_contentid_set():
    """คืน set ของ GP.ContentID (filename uppercase) ทั้งหมด — ใช้เช็คว่า copy เคยทำแล้ว (กัน GP ซ้ำ)"""
    out = set()
    cursor = None
    while True:
        body = {"page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        g = api_notion("POST", f"/databases/{GP_DB}/query", body)
        for p in g.get("results", []):
            cid = "".join(x.get("plain_text", "") for x in p.get("properties", {}).get("ContentID", {}).get("rich_text", [])).strip().upper()
            if cid:
                out.add(cid)
        if not g.get("has_more"):
            break
        cursor = g.get("next_cursor")
    return out

def api_notion(method, url, data=None):
    key = None
    for line in open("/home/lifetofree/.hermes/.env", encoding="utf-8"):
        if line.startswith("NOTION_API_KEY="):
            key = line.split("=", 1)[1].strip().strip('"')
    H = {"Authorization": f"Bearer {key}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}
    b = json.dumps(data).encode() if data else None
    return json.loads(urllib.request.urlopen(urllib.request.Request("https://api.notion.com/v1" + url, b, H, method=method), timeout=30).read())

def container_file_age(container_path):
    """คืนอายุไฟล์ (วินาที) ใน container หรือ None ถ้าไม่มีไฟล์"""
    r = subprocess.run(["docker", "exec", CONTAINER, "python3", "-c",
        f"import os,time;p='{container_path}';print(int(time.time()-os.path.getmtime(p)) if os.path.exists(p) else -1)"],
        capture_output=True, text=True, timeout=30)
    try:
        v = int(r.stdout.strip())
        return v if v >= 0 else None
    except ValueError:
        return None

def main():
    test = "--test" in sys.argv
    state = json.load(open(STATE_F)) if os.path.exists(STATE_F) else {}
    q = api_notion("POST", f"/databases/{CD_DB}/query",
                   {"filter": {"property": "Status", "select": {"equals": "📥 รอ copy"}}, "page_size": 20})
    pages = q.get("results", [])
    if not pages:
        print(f"[{time.strftime('%H:%M')}] ไม่มีหน้า 📥 — ผ่าน")
        return
    sec = json.load(open(SECRETS))["webhooks"]
    copy_url = "https://signal.openbot.run/v1/webhooks/1234d51b-ef50-43a8-9d7d-dac220fe21c9/" + sec["1234d51b-ef50-43a8-9d7d-dac220fe21c9"]
    # 🆕 25 ธ.ค. (root fix GP twin): เช็ค GP มีหน้าของเนื้อหานี้อยู่แล้วหรือยัง — มีแล้ว = ห้ามยิงซ้ำ
    gp_ids = gp_contentid_set()
    print(f"[{time.strftime('%H:%M')}] GP มี {len(gp_ids)} content id (ตรวจกันยิงซ้ำ)")
    for page in pages:
        pid = page["id"]
        if state.get(pid, {}).get("copy_fired"):
            continue  # ยิง copy แล้ว — จบ
        if state.get(pid, {}).get("image_fired") and not state.get(pid, {}).get("copy_fired"):
            pass  # ยิง image ไปแล้ว — ยังต้องเช็คปกเพื่อยิง copy ต่อ
        props = page["properties"]
        fn = ""
        for k, v in props.items():
            if v.get("type") == "rich_text" and v["rich_text"]:
                txt = "".join(x["plain_text"] for x in v["rich_text"]).strip()
                if txt and re.match(r"^\d{8}-cnt-", txt):
                    fn = txt
                    break
        if not fn:
            print(f"[{time.strftime('%H:%M')}] {pid[:8]}: 📥 แต่ไม่มี Filename — ข้าม")
            continue
        fn = fn.replace(".md", "").strip()
        # 🆕 25 ธ.ค. (root fix GP twin): GP มีหน้านี้แล้ว = copy เคยทำ (โดย flow ใดก็ได้) — ห้ามยิงซ้ำ
        if fn.upper() in gp_ids:
            print(f"[{time.strftime('%H:%M')}] {pid[:8]} ({fn}): GP มีอยู่แล้ว — ข้าม (กันซ้ำ)")
            state.setdefault(pid, {})["copy_fired"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            json.dump(state, open(STATE_F, "w"), ensure_ascii=False, indent=1)
            continue
        age = None
        cpath = None
        # หาปกด้วย slug (ชื่อไฟล์จริงมีวันที่นำหน้า: YYYYMMDD-cnt-<fn>.png) — ตัด .md ท้ายออกก่อน (บั๊ก glob หาไม่เจอ)
        fn = fn.replace(".md", "").strip()
        gl = subprocess.run(["docker", "exec", CONTAINER, "sh", "-c",
                             f"ls -1 /data/outbox/covers/*{fn}*.png 2>/dev/null | head -1"],
                            capture_output=True, text=True, timeout=30)
        cpath = gl.stdout.strip()
        if cpath:
            age = container_file_age(cpath)
        if age is None:
            # ไม่มีปก → ยิง content-image แทน hook (Notion webhook down 22 ธ.ค.)
            if state.get(pid, {}).get("image_fired"):
                print(f"[{time.strftime('%H:%M')}] {pid[:8]} ({fn}): รอปก (image ยิงไปแล้ว)")
                continue
            if test:
                print(f"[TEST] จะยิง content-image ให้ {pid[:8]} ({fn})")
                continue
            img_tail = "388e64e7-d261-4b7a-9d1e-c2957ad23b2e"
            img_url = "https://signal.openbot.run/v1/webhooks/" + img_tail + "/" + sec[img_tail]
            payload = json.dumps({"contentId": pid, "status": "รอ copy", "source": "copy-watcher",
                                  "eventId": f"cw-img-{pid[:8]}-{int(time.time())}"}).encode()
            req = urllib.request.Request(img_url, payload, {"Content-Type": "application/json"}, method="POST")
            code = urllib.request.urlopen(req, timeout=60).status
            print(f"[{time.strftime('%H:%M')}] ✅ ยิง content-image {pid[:8]} ({fn}) → HTTP {code} (รอปก แล้วค่อยยิง copy)")
            state.setdefault(pid, {})["image_fired"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            json.dump(state, open(STATE_F, "w"), ensure_ascii=False, indent=1)
            continue
        if age < MIN_AGE_SEC:
            print(f"[{time.strftime('%H:%M')}] {pid[:8]} ({fn}): ปกอายุ {age}s < {MIN_AGE_SEC}s — QC น่าจะยังวิ่ง รอ")
            continue
        # ยิง copy
        payload = json.dumps({"contentId": pid, "status": "รอ copy", "source": "copy-watcher",
                              "eventId": f"cw-{pid[:8]}-{int(time.time())}"}).encode()
        if test:
            print(f"[TEST] จะยิง copy ให้ {pid[:8]} ({fn}) ปกอายุ {age}s")
            continue
        req = urllib.request.Request(copy_url, payload, {"Content-Type": "application/json"}, method="POST")
        code = urllib.request.urlopen(req, timeout=60).status
        print(f"[{time.strftime('%H:%M')}] ✅ ยิง copy {pid[:8]} ({fn}) ปกอายุ {age}s → HTTP {code}")
        state[pid] = {"fired_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "fn": fn, "copy_fired": True}
        json.dump(state, open(STATE_F, "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
