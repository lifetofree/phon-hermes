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
TRACK_ONLY = ["✍️ AW writing", "🔍 Review", "🧬 DNA review", "🔧 แก้ตาม verdict", "🟦 Ready", "✅ Published", "drop"]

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
CD_DB = "3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520"
CD_ORPHAN_STATE = "/home/lifetofree/.hermes/cache/pipeline-bridge-orphan.json"

def log(msg):
    with open(LOG, "a") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")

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
    """{page_id: 'name|status|edited'} ของ Research Topics (edited = last_edited_time ไว้จับเลือกซ้ำ)"""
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
            out[p["id"]] = f"{nm[:60]}|{stx['name'] if stx else '?'}|{p.get('last_edited_time', '')}"
        if not d.get("has_more"):
            break
        cursor = d.get("next_cursor")
    return out

def cd_orphan_sweep(log):
    """owner เลือก b (21 ธ.ค.): หน้า CD 'เกิดมาเป็น 🔍' (AW สร้างพร้อมสถานะ → ไม่มี event เปลี่ยนสถานะให้ trigger จับ)
    เงื่อนไขยิง: Review Note ว่าง (ยังไม่เคยโดนตรวจ) + แก้ล่าสุด >10 นาที + ไม่มี draft run วิ่ง (กันโดน skip ซ้ำ)
    ยิง run เดียวพอ — Critic มี gate เก่าสุดก่อนหยิบเอง; หน้าหลุดจาก 🔍 = ลบ state"""
    import subprocess
    H = {"Authorization": f"Bearer {notion_token()}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}
    body = {"page_size": 20, "filter": {"property": "Status", "select": {"equals": "🔍 Review"}}}
    d = json.loads(urllib.request.urlopen(urllib.request.Request(
        f"https://api.notion.com/v1/databases/{CD_DB}/query", data=json.dumps(body).encode(),
        headers=H, method="POST"), timeout=60).read())
    results = d.get("results", [])
    if not results:
        return
    code = ("import sqlite3;db=sqlite3.connect('/data/.config/OpenBot/openbot.db');"
            "print(db.execute(\"SELECT COUNT(*) FROM workflow_runs WHERE workflow_id='e5967e35-3cbe-4a23-a3d3-c8dc6b471327' AND status='running'\").fetchone()[0])")
    rr = subprocess.run(["docker", "exec", "openbot-real-openbot-1", "python3", "-c", code],
                        capture_output=True, text=True, timeout=60)
    try:
        if int(rr.stdout.strip() or "1") > 0:
            return  # มี run วิ่ง — รอรอบถัดไป (ไม่ยิงทับให้โดน skip)
    except Exception:
        return
    orph = {}
    if os.path.exists(CD_ORPHAN_STATE):
        try:
            orph = json.load(open(CD_ORPHAN_STATE))
        except Exception:
            orph = {}
    live_ids = set()
    now = datetime.now(timezone.utc)
    for p in results:
        pid = p["id"]
        live_ids.add(pid)
        # 💡→🔍 transition (โหมดไอเดียจากพร 24 ธ.ค.): เคยจดว่าเป็น 💡 แล้วพรสลับเป็น 🔍 = ยิง AW ขยายไอเดีย
        curst = ""
        for _k, _v in p.get("properties", {}).items():
            if _k == "Status" and _v.get("type") == "select":
                curst = (_v.get("select") or {}).get("name") or ""
                break
        if curst == "💡 Idea" and not orph.get(pid + ":idea"):
            orph[pid + ":idea"] = True
            json.dump(orph, open(CD_ORPHAN_STATE, "w"), ensure_ascii=False)
            log(f"GP idea: จด CD 💡 Idea ({pid[:8]}) — รอพรสลับเป็น 🔍")
        elif curst == "🔍 Review" and orph.get(pid + ":idea") and not orph.get(pid):
            res = fire(RT_WEBHOOK["url"], pid, "🔍 Review")
            log(f"GP idea→review: ยิง AW ขยายไอเดียพร ({pid[:8]}) {res}")
            orph[pid + ":idea"] = False
            json.dump(orph, open(CD_ORPHAN_STATE, "w"), ensure_ascii=False)
            continue
        if orph.get(pid):
            continue  # ยิงให้หน้านี้ไปแล้ว — รอผล
        rn = p["properties"].get("Review Note", {}).get("rich_text") or []
        if "".join(x.get("plain_text", "") for x in rn).strip():
            continue  # มีรอบตรวจแล้ว = ไม่ใช่กำพร้า
        try:
            age = (now - datetime.fromisoformat(p.get("last_edited_time", "").replace("Z", "+00:00"))).total_seconds() / 60
        except Exception:
            continue
        if age < 10:
            continue  # เพิ่งเกิด/กำลังถูกแต่ง — ให้เวลา 10 นาที
        nm = "".join(x.get("plain_text", "") for x in p["properties"].get("Name", {}).get("title", []))
        res = fire(RT_WEBHOOK["url"], pid, "🔍 Review")
        log(f"CD orphan {nm[:40]} → content-draft: {res}")
        orph[pid] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
        break  # ยิง run เดียวพอต่อรอบ — Critic gate เก่าสุดก่อนจะจัดการที่เหลือเอง
    for k in [k for k in orph if k not in live_ids]:
        del orph[k]  # หน้าหลุดจาก 🔍 แล้ว (โดนตรวจ/เปลี่ยนสถานะ) — เคลียร์
    _adump_json(CD_ORPHAN_STATE, orph)


def _adump_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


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
            out[p["id"]] = (stx["name"] if stx else "?", nm[:60], p.get("last_edited_time", ""))
        if not d.get("has_more"):
            break
        cursor = d.get("next_cursor")
    return out

import sys, time
from datetime import datetime, timedelta, timezone
import crosspost as cpmod

BRIDGE_LOCK = "/home/lifetofree/.hermes/cache/pipeline-bridge.lock"

def load_cp():
    try:
        d = json.load(open(cpmod.CROSSPOST_STATE))
        return d
    except Exception:
        try:
            obj, _ = json.JSONDecoder().raw_decode(open(cpmod.CROSSPOST_STATE).read().strip())
            return obj if isinstance(obj, dict) else {}
        except Exception:
            return {}

def main():
    if os.path.exists(BRIDGE_LOCK) and time.time() - os.path.getmtime(BRIDGE_LOCK) < 600:
        print("bridge: มี instance วิ่งอยู่ (<10 นาที) — ข้าม")
        sys.exit(0)
    open(BRIDGE_LOCK, "w").write(str(time.time()))
    try:
        _main_body()
    finally:
        try: os.remove(BRIDGE_LOCK)
        except Exception: pass

def _main_body():
    st = {}
    if os.path.exists(STATE):
        st = json.load(open(STATE))
    cur = notion_statuses()
    fired = []
    gp_map = {}
    first_run = not st  # run แรก = seed อย่างเดียว กันยิงย้อนหลังทั้ง db
    CD_FIRES_ENABLED = False  # พรสั่ง 18 ธ.ค.: ปิด CD flip→webhook (รอ Notion webhook แทน — schedules ของ flow เป็น fallback)
    for cid, status in cur.items():
        prev = st.get(cid)
        if first_run:
            continue
        if prev != status and status in WEBHOOKS and CD_FIRES_ENABLED:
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
    # เซฟ state ของ CD ทันที (เดิม dump ท้าย main — ถ้า section หลัง crash = state ค้างเก่า → ยิงซ้ำทุกรอบ = บั๊กลูป 18 ธ.ค.)
    cpmod._adump(STATE, cur)
    # --- 🆕 19 ธ.ค. race guard: 📥 มีปก+sidecar ครบแต่ยังไม่มี GP row → ยิง copy แทน ---
    # เคส: IG ยิง gen เสร็จแต่ไฟล์ปกมาทีหลัง QC/gate เช็ค → ทุกตัวข้าม → ไม่มีใครยิงซ้ำ (เคส Hermes Mobile 18:00)
    try:
        import subprocess as _sp_mod
        _sp_run = _sp_mod.run
        _rg_file = os.path.expanduser("~/.hermes/cache/pipeline-bridge-raceguard.json")
        _rg = json.load(open(_rg_file)) if os.path.exists(_rg_file) else {}
        _inbox = [cid for cid, s in cur.items() if s == "📥 รอ copy"]
        if _inbox and not first_run:
            _cw = WEBHOOKS.get("📥 รอ copy")
            _gp = gp_pair_map()
            for cid in _inbox:
                if _rg.get(cid):
                    continue
                if _gp.get(cid):  # มี GP row แล้ว = copy เคยทำงาน
                    _rg[cid] = "has-gp"; continue
                _probe = _sp_run(["docker", "exec", "openbot-real-openbot-1", "sh", "-c",
                    f'for f in /data/outbox/covers/{cid}.png /data/outbox/covers/{cid}.title.txt /data/outbox/covers/{cid}.caption.txt /data/outbox/covers/{cid}.description.txt /data/outbox/covers/{cid}.alt.txt; do [ -s "$f" ] || exit 1; done; echo OK'],
                    capture_output=True, text=True, timeout=30)
                if "OK" not in (_probe.stdout or ""):
                    continue  # ปก/sidecar ยังไม่ครบ — รอ tick หน้า
                # 🆕 25 ธ.ค. (root fix GP twin): ปิด race-guard ยิง copy — copy_watcher เป็นผู้ยิงเดียว
                _rg[cid] = "disabled-single-dispatcher"
                msg = f"race-guard {cid}: ปิดยิง copy แล้ว (copy_watcher เป็นผู้ยิงเดียว — กัน GP twin)"
                log(msg); fired.append(msg)
                continue
        json.dump(_rg, open(_rg_file, "w"))
    except Exception as _rge:
        log(f"race-guard error: {_rge}")
    # --- Research Topics sweep: flip 'เลือกแล้ว' → ยิง content-draft ---
    rst = {}
    if os.path.exists(RT_STATE):
        rst = json.load(open(RT_STATE))
    rt_cur = rt_statuses()
    rt_first = not rst
    for tid, val in rt_cur.items():
        parts = val.split("|")
        nm, curst, edited = parts[0], parts[-2], parts[-1]
        prev = rst.get(tid) or ""
        if rt_first:
            rst[tid] = val  # รอบแรก = seed อย่างเดียว ไม่ยิง
            continue
        if prev and len(prev.split("|")) < 3:
            rst[tid] = val  # ย้าย format เก่า (name|status) → ใหม่ โดยไม่ยิงซ้ำ (ของเดิมยิงไปแล้ว)
            continue
        pp = prev.split("|") if prev else []
        prevst = pp[-2] if len(pp) >= 2 else None
        prev_ed = pp[-1] if len(pp) >= 3 else None
        # ยิงเมื่อ: เลือกแล้ว และ (เพิ่งเปลี่ยนเป็นเลือกแล้ว หรือ แก้แถวใหม่ = เลือกซ้ำ topic เดิม)
        if curst == "เลือกแล้ว" and (prevst != "เลือกแล้ว" or edited != prev_ed):
            res = fire(RT_WEBHOOK["url"], tid, curst)
            msg = f"RT {nm[:40]} → {RT_WEBHOOK['flow']}: {res}"
            log(msg); fired.append(msg)
    json.dump(rt_cur, open(RT_STATE, "w"))
    # --- CD orphan sweep: หน้า 'เกิดมาเป็น 🔍' ไม่มีรอบตรวจ → ยิง draft (owner เลือก b 21 ธ.ค.) ---
    try:
        cd_orphan_sweep(log)
    except Exception as e:
        log(f"CD orphan sweep ERR: {str(e)[:80]}")
    # --- RT archive-on-CD: CD ถูกสร้าง = archive แถว RT ต้นทางทันที (owner 25 ธ.ค. — ยกเลิกสถานะ ส่งเขียนแล้ว) ---
    try:
        import subprocess as _sp_rta
        _r = _sp_rta.run(["/usr/bin/python3", "/home/lifetofree/.hermes/scripts/rt_archive_on_cd.py"],
                         capture_output=True, text=True, timeout=180)
        if _r.returncode != 0:
            log(f"RT archive-on-CD ERR: {(_r.stderr or '')[:100]}")
    except Exception as e:
        log(f"RT archive-on-CD ERR: {str(e)[:80]}")
    # --- GP sweep: ✅ + divider+รูป (จับตาม edited) → cross-post FB + IG ---
    cp_state = load_cp()
    gst = cp_state.get("gp_status", {})
    if not os.path.exists(cpmod.CROSSPOST_STATE):
        json.dump({"gp_status": gst, "crosspost": st.get("crosspost", {})}, open(cpmod.CROSSPOST_STATE, "w")); os.chmod(cpmod.CROSSPOST_STATE, 0o600)
    try:
        tok_st = json.load(open(cpmod.AUTH_STATE))  # ไฟล์ token จริง (มี page_token_never)
    except Exception:
        tok_st = {}
    posting_token = tok_st.get("page_token_never") or st.get("page_token_never") or tok_st.get("system_token") or st.get("system_token") or st.get("fb_page_token")  # never-expiring ก่อนเสมอ
    st.setdefault("ig_id", "17841477740586397")
    gcur = gp_all_statuses()
    gfirst = not gst
    threshold = (datetime.now(timezone.utc) - timedelta(hours=72)).strftime("%Y-%m-%dT%H:%M:%S")
    seven_days = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%S")
    did = []
    gcur = dict(sorted(gcur.items(), key=lambda kv: kv[1][2], reverse=True))  # แก้ใหม่ก่อน
    fires = 0
    MAX_PER_SWEEP = 1  # กันท่วมเพจ — 1 โพสต์/รอบ (5 นาที)
    for gpid, (gstx, gname, gedit) in gcur.items():
        if gstx != "✅ Published":
            continue
        rec = cp_state.get("crosspost", {}).get(gpid) or {}
        if rec.get("fb") == "skip-old":
            continue
        fb_on = getattr(cpmod, "FB_ENABLED", False)
        ig_on = getattr(cpmod, "IG_ENABLED", False)
        # ⚠️ flip จริง = แถวถูกแก้หลังจุด bulk-seed (พร flip หลัง 18:21 ไทย = วงจรสดทันที)
        seeded_at = rec.get("bulk_seeded_at")
        if seeded_at and gedit > seeded_at:
            for k in ("site_url_seen", "attempted", "fb", "fb_post_id", "ig", "ig_attempts", "wp_date_patched", "bulk_seeded_at"):
                rec.pop(k, None)
        # need_wp = ขา WP: เฉพาะแถวที่ "พร flip เอง" (ไม่มี bulk_seeded_at = ไม่ใช่บทเก่ากอง archive)
        # บทเก่า 314 ที่ bulk-seeded = ไม่แตะสมบัติ (ต้องการ rerun แถวไหน = รีเซ็ต record แถวนั้นด้วยมือ)
        need_wp = (not rec.get("site_url_seen")) and (not rec.get("bulk_seeded_at"))
        allow_create = gedit >= seven_days
        need_fb = getattr(cpmod, "FB_ENABLED", False) and rec.get("fb") != "ok"
        need_ig = getattr(cpmod, "IG_ENABLED", False) and (rec.get("fb") == "ok") and rec.get("ig") != "ok" and (rec.get("ig_attempts") or 0) < 12
        # [25 ธ.ค.] wait = ค้างรอ divider/รูป (ติดเนื้อหา ไม่ใช่ token) — แถวยังไม่ถูกแก้ = ไม่มีอะไรจะทำ ข้ามทั้งรอบ
        # (พรแก้แถว = gedit เปลี่ยน → เงื่อนไขตีกลับ → ตรวจและโพสต์ตามดีไซน์เดิม)
        if rec.get("status") == "wait" and rec.get("edited") == gedit and not (need_ig):
            continue
        if rec.get("attempted") and rec.get("edited") == gedit and not (need_fb or need_ig or need_wp):
            continue
        if need_fb and gedit < seven_days:
            rec["fb"] = "skip-old"; rec["attempted"] = True; rec["edited"] = gedit
            continue  # บทเก่าเกิน 7 วัน = ไม่โพสต์ย้อนหลัง
        if (need_fb or need_ig or need_wp) and fires >= MAX_PER_SWEEP:
            continue  # จำกัดจังหวะ — รอบหน้าค่อยยิงต่อ
        if not (need_fb or need_ig or need_wp):
            continue
        fires += 1
        # seed record ที่ persist ไว้เข้า st (ไม่งั้น run_crosspost เห็น record เปล่า → flag หาย → วันที่โดนดันซ้ำ)
        st.setdefault("crosspost", {}).setdefault(gpid, rec)
        res = cpmod.run_crosspost(gpid, gname, st, log, posting_token, notion_token(), edited=gedit, allow_create=allow_create)
        log(f"GP crosspost {gname[:30]}: {res}"); did.append(gname[:30])
        cps = load_cp()
        cps.setdefault("crosspost", {})[gpid] = st["crosspost"].get(gpid, {})
        cps["gp_status"] = {k: v[0] for k, v in gcur.items()}
        cpmod._adump(cpmod.CROSSPOST_STATE, cps); os.chmod(cpmod.CROSSPOST_STATE, 0o600)
    if not os.path.exists(cpmod.CROSSPOST_STATE):
        cpmod._adump(cpmod.CROSSPOST_STATE, {"gp_status": {k: v[0] for k, v in gcur.items()}, "crosspost": st.get("crosspost", {})}); os.chmod(cpmod.CROSSPOST_STATE, 0o600)
    # IG retry ค้าง (fb ok + ig fail <12 — รอ propagate โดยไม่ต้องมีใครแก้แถว) — ทำเฉพาะเมื่อ IG เปิด
    if getattr(cpmod, "IG_ENABLED", False):
        _cp_now = load_cp().get("crosspost")
        for gpid, cpd in (_cp_now or {}).items():
            if cpd.get("status") == "done" and cpd.get("fb") == "ok" and cpd.get("ig") != "ok" and (cpd.get("ig_attempts") or 0) < 12:
                nm, ged = (gcur.get(gpid) or ("?", "?", ""))[1], (gcur.get(gpid) or ("?", "?", ""))[2]
                res = cpmod.run_crosspost(gpid, nm, st, log, posting_token, notion_token(), edited=ged)
                log(f"CP retry IG {gpid[:8]}: {res}")
                cps = json.load(open(cpmod.CROSSPOST_STATE))
                cps.setdefault("crosspost", {})[gpid] = st["crosspost"].get(gpid, {})
                cpmod._adump(cpmod.CROSSPOST_STATE, cps); os.chmod(cpmod.CROSSPOST_STATE, 0o600)
    cp_state["gp_status"] = {k: v[0] for k, v in gcur.items()}
    # merge records เข้าไป (เดิม = REPLACE ทั้งไฟล์ด้วยของรอบนั้น = ล้าง flag ทุกตัว = ต้นเหตุสร้างซ้ำไม่จบ!)
    cp_state.setdefault("crosspost", {}).update(st.get("crosspost", {}))
    cpmod._adump(cpmod.CROSSPOST_STATE, cp_state); os.chmod(cpmod.CROSSPOST_STATE, 0o600)
    # 🆕 19 ธ.ค.: ปิด lifecycle ให้อัตโนมัติ — GP ✅ → CD flip ✅ Published + RT archive (เดิมเป็นขั้นมือล้วน)
    try:
        _ps_mark = os.path.expanduser("~/.hermes/cache/pipeline-bridge-psync.marker")
        if not os.path.exists(_ps_mark) or time.time() - os.path.getmtime(_ps_mark) >= 300:
            open(_ps_mark, "w").write(str(time.time()))
            import io as _io, contextlib as _ctx
            import sync_gap_programmer_content as _sync
            _cap = _io.StringIO()
            with _ctx.redirect_stdout(_cap):
                _sync.flip_published_sources()
                _sync.archive_written_topics()
            _hits = [l.strip() for l in _cap.getvalue().splitlines() if ("flip source" in l or "archive topic" in l)]
            if _hits:
                fired.append("publish-sync: " + "; ".join(_hits[:6]))
    except Exception as _pse:
        log(f"publish-sync error: {_pse}")
    if did:
        fired.append("cross-post: " + ", ".join(did))
    cpmod._adump(STATE, cur)
    if fired:
        log(" | ".join(fired))
        print(f"🌉 pipeline-bridge: " + " · ".join(fired))

if __name__ == "__main__":
    main()
