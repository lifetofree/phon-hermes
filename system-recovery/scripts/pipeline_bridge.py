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

# GP mirroring: CD flip ถึงสถานะเหล่านี้ → GP คู่ (จับคู่ด้วย ContentID) เดินตามอัตโนมัติ
GP_DB = "303df8d8-8d8c-8013-baa1-c2fd25e7c9a5"
GP_MAP = {"🟧 Visualizing": "🟧 Visualizing", "🟦 Ready": "🟦 Ready"}  # ✅ ไม่ mirror แล้ว — ✅ = มือพร (สัญญาณ cross-post)

# Research Topics sweep: flip เป็น 'เลือกแล้ว' → ยิง content-draft webhook (Distiller ค้น → AW เขียน)
RT_DB = "427df8d8-8d8c-815e-98d1-e2f3f0bfb8df"
RT_WEBHOOK = {
    "url": "https://signal.openbot.run/v1/webhooks/f627d42a-519c-417e-91f6-f52544bcf4f6/xqCzlnVLdCXi6Dbs0ZFGSX4Ly4zys_7O4MJjGzvIY8E",
    "flow": "content-draft",
}
RT_STATE = "/home/lifetofree/.hermes/cache/pipeline-bridge-state-rt.json"

def log(msg):
    with open(LOG, "a") as f:
        f.write(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")

def notion_token():
    env = open(os.path.expanduser("~/.hermes/.env")).read()
    return re.search(r'NOTION_API_KEY\s*=\s*["\']?([^"\n]+)', env).group(1).strip()

def gp_pair_map():
    """คืน {ContentID: (page_id, สถานะปัจจุบัน)} ของ GP ทุกแถว"""
    H = {"Authorization": f"Bearer {notion_token()}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}
    out, cursor = {}, None
    while True:
        body = {"page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        d = json.loads(urllib.request.urlopen(urllib.request.Request(
            f"https://api.notion.com/v1/databases/{GP_DB}/query",
            data=json.dumps(body).encode(), headers=H, method="POST"), timeout=60).read())
        for p in d.get("results", []):
            props = p["properties"]
            cid = "".join(x.get("plain_text", "") for x in props.get("ContentID", {}).get("rich_text", []))
            st = props.get("Status", {}).get("select")
            if cid:
                out[cid] = (p["id"], st["name"] if st else "")
        if not d.get("has_more"):
            break
        cursor = d.get("next_cursor")
    return out

def gp_set_status(page_id, status):
    H = {"Authorization": f"Bearer {notion_token()}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}
    body = {"properties": {"Status": {"select": {"name": status}}}}
    r = urllib.request.urlopen(urllib.request.Request(
        f"https://api.notion.com/v1/pages/{page_id}",
        data=json.dumps(body).encode(), headers=H, method="PATCH"), timeout=60)
    return f"HTTP {r.status}"

def notion_statuses():
    tok = notion_token()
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

def rt_statuses():
    """{page_id: 'name|status'} ของ Research Topics"""
    H = {"Authorization": f"Bearer {notion_token()}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}
    out, cursor = {}, None
    while True:
        body = {"page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        d = json.loads(urllib.request.urlopen(urllib.request.Request(
            f"https://api.notion.com/v1/databases/{RT_DB}/query",
            data=json.dumps(body).encode(), headers=H, method="POST"), timeout=60).read())
        for p in d.get("results", []):
            stx = p["properties"].get("Status", {}).get("select")
            nm = "".join(x.get("plain_text", "") for x in p["properties"].get("Name", {}).get("title", []))
            out[p["id"]] = f"{nm[:60]}|{stx['name'] if stx else '?'}"
        if not d.get("has_more"):
            break
        cursor = d.get("next_cursor")
    return out

def gp_all_statuses():
    """{page_id: (status, name)} ของ GP ทุกแถว"""
    H = {"Authorization": f"Bearer {notion_token()}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}
    out, cursor = {}, None
    while True:
        body = {"page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        d = json.loads(urllib.request.urlopen(urllib.request.Request(
            f"https://api.notion.com/v1/databases/{GP_DB}/query",
            data=json.dumps(body).encode(), headers=H, method="POST"), timeout=60).read())
        for p in d.get("results", []):
            stx = p["properties"].get("Status", {}).get("select")
            nm = "".join(x.get("plain_text", "") for x in p["properties"].get("Headline", {}).get("title", []))
            out[p["id"]] = (stx["name"] if stx else "?", nm[:60])
        if not d.get("has_more"):
            break
        cursor = d.get("next_cursor")
    return out

def main():
    st = {}
    if os.path.exists(STATE):
        st = json.load(open(STATE))
    cur = notion_statuses()
    fired = []
    gp_map = {}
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
        if prev != status and status in GP_MAP:
            if not gp_map:
                gp_map = gp_pair_map()
            gp = gp_map.get(cid)
            if gp and gp[1] != GP_MAP[status]:
                res = gp_set_status(gp[0], GP_MAP[status])
                msg = f"GP {cid} → {GP_MAP[status]}: {res}"
                log(msg); fired.append(msg)
            elif not gp:
                log(f"GP {cid}: ไม่พบแถวคู่ใน GP — ข้าม")
        elif prev != status and prev not in (None, "?") and status in TRACK_ONLY:
            log(f"track: {cid} → {status} (ไม่มี webhook — บันทึกไว้)")
    # --- Research Topics sweep: flip 'เลือกแล้ว' → ยิง content-draft ---
    rst = {}
    if os.path.exists(RT_STATE):
        rst = json.load(open(RT_STATE))
    rt_cur = rt_statuses()
    rt_first = not rst
    for tid, val in rt_cur.items():
        curst = val.split("|")[-1]
        prevst = (rst.get(tid) or "").split("|")[-1] if rst.get(tid) else None
        if rt_first or curst == prevst:
            continue
        if curst == "เลือกแล้ว":
            res = fire(RT_WEBHOOK["url"], tid, curst)
            msg = f"RT {val.split('|')[0][:40]} → {RT_WEBHOOK['flow']}: {res}"
            log(msg); fired.append(msg)
    json.dump(rt_cur, open(RT_STATE, "w"))
    # --- GP sweep: flip ✅ Published (มือพร) → cross-post FB + IG ---
    import crosspost as cpmod
    cp_state = {}
    if os.path.exists(cpmod.CROSSPOST_STATE):
        cp_state = json.load(open(cpmod.CROSSPOST_STATE))
    gst = cp_state.get("gp_status", {})
    posting_token = st.get("real_page_token") or st.get("fb_page_token")
    gcur = gp_all_statuses()
    gfirst = not gst
    for gpid, (gstx, gname) in gcur.items():
        prev = gst.get(gpid)
        if gfirst or prev == gstx:
            continue
        if gstx == "✅ Published" and posting_token:
            res = cpmod.run_crosspost(gpid, gname, st, log, posting_token, notion_token())
            log(f"GP crosspost {gname[:30]}: {res}")
    # retry IG ค้าง (FB ok + IG ยังไม่สำเร็จ <12 ครั้ง — รอ propagate/ชั่วคราว)
    for gpid, cpd in list(st.get("crosspost", {}).items()):
        if cpd.get("fb") == "ok" and cpd.get("ig") != "ok" and (cpd.get("ig_attempts") or 0) < 12:
            nm = gcur.get(gpid, ("?", "?"))[1]
            res = cpmod.run_crosspost(gpid, nm, st, log, posting_token, notion_token())
            log(f"CP retry IG {gpid[:8]}: {res}")
    cp_state["gp_status"] = {k: v[0] for k, v in gcur.items()}
    cp_state["crosspost"] = st.get("crosspost", {})
    json.dump(cp_state, open(cpmod.CROSSPOST_STATE, "w")); os.chmod(cpmod.CROSSPOST_STATE, 0o600)
    json.dump(cur, open(STATE, "w"))
    if fired:
        log(" | ".join(fired))
        print(f"🌉 pipeline-bridge: " + " · ".join(fired))

if __name__ == "__main__":
    main()
