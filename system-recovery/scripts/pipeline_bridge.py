#!/usr/bin/env python3
# pipeline-bridge: เฝ้าสถานะ Content Drafts — เจอ flip เข้าสถานะจุดส่งต่อ = ยิง webhook ของ flow ถัดไปทันที
# (event-driven pipeline: flip ปุ๊บ = flow ถัดไปทำงานปั๊บ ไม่ต้องรอ cron รอบ)
# cron: */5 * * * * no_agent — เงียบยกเว้นมี action/error (watchdog pattern)
import subprocess, json, os, re, sys, datetime, urllib.request, urllib.error

STATE = "/home/lifetofree/.hermes/cache/pipeline-bridge-state.json"
LOG = "/home/lifetofree/.hermes/cache/pipeline-bridge.log"

# สถานะ → webhook (URL-with-secret)
WEBHOOKS = {
    "🏁 พร้อมโพสต์": {
        "url": "https://signal.openbot.run/v1/webhooks/388e64e7-d261-4b7a-9d1e-c2957ad23b2e/ipM0S-NX2heue7NwQVWGawHnWv2RX5SeYGFtkm5laPw",
        "flow": "content-image",
    },
    "📥 รอ copy": {
        "url": "https://signal.openbot.run/v1/webhooks/1234d51b-ef50-43a8-9d7d-dac220fe21c9/LgQgjnrilo7TCLzHtXlxfLgGypjMBnflT9hG34VgM30",
        "flow": "content-copy",
    },
}
# สถานะพวกนี้ "แค่ seed" — ยังไม่มี flow ถูก trigger (เก็บไว้กันยิงย้อนหลัง)
TRACK_ONLY = ["✍️ AW writing", "🔍 Benz review", "🧬 DNA review", "🔧 แก้ตาม verdict", "🟦 Ready", "✅ Published", "drop"]

def log(msg):
    with open(LOG, "a") as f:
        f.write(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")

def notion_statuses():
    env = open(os.path.expanduser("~/.hermes/.env")).read()
    tok = re.search(r'NOTION_API_KEY\s*=\s*["\']?([^"\n]+)', env).group(1).strip()
    H = {"Authorization": f"Bearer {tok}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}
    out = {}
    cursor = None
    while True:
        body = {"page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        r = urllib.request.urlopen(urllib.request.Request(
            "https://api.notion.com/v1/databases/3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520/query",
            data=json.dumps(body).encode(), headers=H, method="POST"), timeout=60)
        d = json.loads(r.read())
        for p in d.get("results", []):
            try:
                cid = p["properties"].get("Content ID", {}).get("rich_text", [])
                cid = cid[0]["plain_text"] if cid else p["id"]
                st = p["properties"].get("Status", {}).get("select")
                out[cid] = st["name"] if st else "?"
            except Exception:
                continue
        if not d.get("has_more"):
            break
        cursor = d.get("next_cursor")
    return out

def fire(url, content_id, status):
    body = {"contentId": content_id, "status": status, "source": "pipeline-bridge",
            "eventId": f"{content_id}:{status}"}
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        r = urllib.request.urlopen(req, timeout=60)
        return f"HTTP {r.status}"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code} {e.read()[:80]}"
    except Exception as e:
        return f"ERR {str(e)[:60]}"

def main():
    st = {}
    if os.path.exists(STATE):
        st = json.load(open(STATE))
    cur = notion_statuses()
    fired = []
    first_run = not st  # run แรก = seed อย่างเดียว กันยิงย้อนหลังทั้ง db
    for cid, status in cur.items():
        prev = st.get(cid)
        if first_run:
            continue
        if prev != status and status in WEBHOOKS:
            w = WEBHOOKS[status]
            res = fire(w["url"], cid, status)
            msg = f"{cid} → {status} → {w['flow']}: {res}"
            log(msg); fired.append(msg)
        elif prev != status and prev not in (None, "?") and status in TRACK_ONLY:
            log(f"track: {cid} → {status} (ไม่มี webhook — บันทึกไว้)")
    json.dump(cur, open(STATE, "w"))
    if fired:
        log(" | ".join(fired))
        print(f"🌉 pipeline-bridge: " + " · ".join(fired))

if __name__ == "__main__":
    main()
