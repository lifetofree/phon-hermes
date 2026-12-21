#!/usr/bin/env python3
"""pipeline-heartbeat — เฝ้าว่าสายพานทั้งระบบยังเดินอยู่ (no_agent cron, 0 token)
เช็ค 4 กลุ่ม (เงียบเมื่อปกติ, alert เข้า Telegram เมื่อพบความผิดปกติใหม่):
  A) บริการชีวิต: openbot container / llama-server / unsloth-studio / ComfyUI / notion-hook / wh-relay
  B) run ค้างซ้ำ: draft run วิ่งเกิน 50 นาที (watchdog ควรตัดที่ 45 — ยังเหลือ = watchdog ไม่ทำงาน) / watchdog ตัดวันนี้ ≥3 ครั้ง
  C) คิวนิ่ง: RT "เลือกแล้ว" > 0 ค้างเกิน 6 ชม. และไม่มี CD หน้าใหม่แก้ในช่วงนั้น = สายเขียนนิ่ง
  D) หน้าค้าง: 🔍/🔧/✍️ ค้างสถานะเดิมเกิน 24 ชม. (🧬/📥/🏁 เป็นโซน owner ไม่เตือน)
state: ~/.hermes/cache/pipeline-heartbeat-state.json (dedupe — alert ครั้งเดียวต่อเงื่อนไข, หายแล้วเคลียร์)
"""
import json, os, re, subprocess, sys, time
from datetime import datetime, timezone, timedelta

STATE = os.path.expanduser("~/.hermes/cache/pipeline-heartbeat-state.json")
CONTAINER = "openbot-real-openbot-1"
WATCH_KILL_LOG = os.path.expanduser("~/hermes-agent/watchdog-kills.log")
RT_DB = "427df8d8-8d8c-815e-98d1-e2f3f0bfb8df"
CD_DB = "3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520"
RT_STALL_H = 6
PAGE_STALL_H = 24
SYSTEM_STATUSES = {"🔍 Benz review", "🔧 แก้ตาม verdict", "✍️ AW writing"}


def sh(*args, timeout=30):
    return subprocess.run(list(args), capture_output=True, text=True, timeout=timeout)


def service_active(name):
    r = sh("systemctl", "--user", "is-active", name)
    return r.stdout.strip() == "active"


def load_state():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except Exception:
        return {}


def save_state(st):
    json.dump(st, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def notion_query(tok, db_id, body):
    env = dict(os.environ)
    if not env.get("NOTION_API_KEY"):
        try:
            for line in open(os.path.expanduser("~/.hermes/.env"), encoding="utf-8"):
                if line.startswith("NOTION_API_KEY="):
                    env["NOTION_API_KEY"] = line.split("=", 1)[1].strip().strip('"')
                    break
        except Exception:
            pass
    code = (
        "import os,json,urllib.request;"
        "key=os.environ['NOTION_API_KEY'];"
        "H={'Authorization':f'Bearer {key}','Notion-Version':'2022-06-28','Content-Type':'application/json'};"
        f"body=json.loads({json.dumps(json.dumps(body))});"
        f"req=urllib.request.Request('https://api.notion.com/v1/databases/{db_id}/query',json.dumps(body).encode(),H,method='POST');"
        "print(json.dumps(json.loads(urllib.request.urlopen(req,timeout=30).read())))"
    )
    r = subprocess.run(["/usr/bin/python3", "-c", code], capture_output=True, text=True,
                       timeout=60, env=env)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {}


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def age_h(iso):
    try:
        return (datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00"))).total_seconds() / 3600
    except Exception:
        return 0


def main():
    alerts = []
    st = load_state()
    now = datetime.now(timezone.utc)

    # --- A) บริการชีวิต ---
    dead = []
    r = sh("docker", "ps", "--format", "{{.Names}}")
    if CONTAINER not in r.stdout.split():
        dead.append("openbot container")
    for svc in ("notion-hook.service", "openbot-wh-relay.service",
                "unsloth-studio.service", "comfyui-server.service"):
        if not service_active(svc):
            dead.append(svc)
    pidf = os.path.expanduser("~/.unsloth/studio/llama-server.pid")
    lpid = ""
    try:
        lpid = open(pidf).read().strip().split(":")[0]
    except Exception:
        pass
    if not lpid or not os.path.exists(f"/proc/{lpid}"):
        dead.append("llama-server (pid ตาย)")
    if dead:
        key = "svc:" + ",".join(sorted(dead))
        if not st.get(key):
            alerts.append(f"🚨 heartbeat: บริการตาย → {', '.join(dead)}")
            st[key] = {"since": now_iso()}
    # เคลียร์ key บริการที่ฟื้น
    for k in [k for k in st if k.startswith("svc:")]:
        names = k[4:]
        alive = []
        for n in names.split(","):
            if n == "openbot container":
                rr = sh("docker", "ps", "--format", "{{.Names}}")
                alive.append(CONTAINER in rr.stdout.split())
            elif n == "llama-server (pid ตาย)":
                alive.append(False)
            else:
                alive.append(service_active(n))
        if all(alive):
            del st[k]

    # --- B) run ค้างซ้ำ ---
    code = ("import sqlite3;db=sqlite3.connect('/data/.config/OpenBot/openbot.db');"
            "db.row_factory=sqlite3.Row;"
            "r=db.execute(\"SELECT number,status,started_at FROM workflow_runs WHERE workflow_id='e5967e35-3cbe-4a23-a3d3-c8dc6b471327' ORDER BY rowid DESC LIMIT 1\").fetchone();"
            "print(str(r['number'])+'|'+str(r['status'])+'|'+str(r['started_at']))")
    rr = sh("docker", "exec", CONTAINER, "python3", "-c", code, timeout=60).stdout.strip()
    if rr and rr.split("|")[1] == "running":
        num, _, started = rr.split("|")
        ah = age_h(started)
        if ah > 0.9:  # ~54 นาที — watchdog ควรตัดที่ 45
            key = f"runstuck:{num}"
            if not st.get(key):
                alerts.append(f"🚨 heartbeat: draft run #{num} วิ่งค้าง {ah:.1f} ชม. — watchdog ยังไม่ตัด")
                st[key] = {"since": now_iso()}
    else:
        for k in [k for k in st if k.startswith("runstuck:")]:
            del st[k]
    kills_today = 0
    try:
        if os.path.exists(WATCH_KILL_LOG):
            today = time.strftime("%Y-%m-%d")
            kills_today = sum(1 for l in open(WATCH_KILL_LOG, encoding="utf-8", errors="ignore") if today in l)
    except Exception:
        pass
    if kills_today >= 3:
        key = "kills-today"
        if not st.get(key):
            alerts.append(f"🚨 heartbeat: watchdog ตัด run แล้ววันนี้ {kills_today} ครั้ง — สายพานกำลังติดซ้ำ")
            st[key] = {"since": now_iso()}
    else:
        st.pop("kills-today", None)

    # --- C) คิวนิ่ง (RT เลือกแล้ว) ---
    tok_env = dict(os.environ)
    rt = notion_query(tok_env.get("NOTION_API_KEY", ""), RT_DB, {"page_size": 100})
    sel = 0
    for row in rt.get("results", []):
        sts = next((v for v in row.get("properties", {}).values() if v.get("type") == "select"), None)
        if sts and (sts.get("select") or {}).get("name") == "เลือกแล้ว":
            sel += 1
    if sel > 0:
        if "rt-stall-since" not in st:
            st["rt-stall-since"] = now_iso()
        elif age_h(st["rt-stall-since"]) > RT_STALL_H:
            key = "rt-stall"
            if not st.get(key):
                alerts.append(f"🚨 heartbeat: คิว 'เลือกแล้ว' {sel} หัวข้อ ค้างมาแล้ว {age_h(st['rt-stall-since']):.0f} ชม. โดยไม่มีหน้าใหม่ — สายเขียนนิ่ง")
                st[key] = {"since": st["rt-stall-since"]}
    else:
        st.pop("rt-stall-since", None)
        st.pop("rt-stall", None)

    # --- D) หน้าค้าง (🔍/🔧/✍️ เกิน 24 ชม.) ---
    cd = notion_query(tok_env.get("NOTION_API_KEY", ""), CD_DB, {"page_size": 100})
    stuck_pages = []
    for row in cd.get("results", []):
        sts = next((v for v in row.get("properties", {}).values() if v.get("type") == "select"), None)
        sname = (sts.get("select") or {}).get("name") if sts else "?"
        if sname in SYSTEM_STATUSES:
            ah = age_h(row.get("last_edited_time", now_iso()))
            if ah > PAGE_STALL_H:
                nm = "".join(t.get("plain_text", "") for t in
                             next(v["title"] for v in row.get("properties", {}).values()
                                  if v.get("type") == "title"))
                stuck_pages.append(f"{nm[:30]} ({sname} {ah:.0f}ชม.)")
    if stuck_pages:
        key = "pages-stuck"
        if not st.get(key):
            alerts.append("🚨 heartbeat: หน้าค้างเกิน 24 ชม. → " + " · ".join(stuck_pages[:5]))
            st[key] = {"since": now_iso(), "pages": stuck_pages}
    else:
        st.pop("pages-stuck", None)

    save_state(st)

    if alerts:
        for a in alerts[:6]:
            print(a)
    sys.exit(0)


if __name__ == "__main__":
    main()
