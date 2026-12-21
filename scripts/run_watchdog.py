#!/usr/bin/env python3
"""OpenBot run watchdog — ตัด run ค้างเกิน 45 นาที (สถานะ running แต่ไม่จบ)
รูปแบบเดียวกับ pipeline_heartbeat.py: docker exec python3 -c + string-concat (เลี่ยง nested f-string
ที่เคยพังเงียบ ๆ จาก escaping). โหมด --test = รายงานอย่างเดียว ไม่ตัด.
"""
import json, os, subprocess, sys
from datetime import datetime, timezone

THRESHOLD_MIN = 45
CONTAINER = "openbot-real-openbot-1"
KILL_LOG = os.path.expanduser("~/hermes-agent/watchdog-kills.log")


def docker_py(code, timeout=60):
    r = subprocess.run(["docker", "exec", CONTAINER, "python3", "-c", code],
                       capture_output=True, text=True, timeout=timeout)
    return r


def detect():
    code = ("import json, sqlite3, datetime;"
            "con = sqlite3.connect('file:/data/.config/OpenBot/openbot.db?mode=ro', uri=True);"
            "rows = con.execute(\"SELECT r.run_id, w.title, r.started_at FROM workflow_runs r "
            "JOIN workflows w ON w.workflow_id=r.workflow_id WHERE r.status='running'\").fetchall();"
            "now = datetime.datetime.now(datetime.timezone.utc);"
            "out = [];"
            "for rid, title, st in rows:"
            "    mins = (now - datetime.datetime.fromisoformat(st.replace('Z','+00:00'))).total_seconds()/60;"
            "    out.append([rid, title, st, round(mins,1)]);"
            "print(json.dumps(out))")
    r = docker_py(code)
    try:
        return [x for x in json.loads(r.stdout) if x[3] >= THRESHOLD_MIN]
    except Exception:
        sys.stderr.write("watchdog: อ่าน db ไม่ได้ — %s\n" % r.stderr[:120])
        return []


def main():
    test_mode = "--test" in sys.argv
    stale = detect()
    if test_mode:
        all_running = []
        code = ("import json, sqlite3, datetime;"
                "con = sqlite3.connect('file:/data/.config/OpenBot/openbot.db?mode=ro', uri=True);"
                "rows = con.execute(\"SELECT r.run_id, w.title, r.started_at FROM workflow_runs r "
                "JOIN workflows w ON w.workflow_id=r.workflow_id WHERE r.status='running'\").fetchall();"
                "now = datetime.datetime.now(datetime.timezone.utc);"
                "out = [];"
                "for rid, title, st in rows:"
                "    mins = (now - datetime.datetime.fromisoformat(st.replace('Z','+00:00'))).total_seconds()/60;"
                "    out.append([rid[:8], title[:30], round(mins,1)]);"
                "print(json.dumps(out))")
        r = docker_py(code)
        try:
            print("running ทั้งหมด:", json.loads(r.stdout))
        except Exception:
            print("อ่าน db ไม่ได้:", r.stderr[:120])
        print("ผ่านเกณฑ์ตัด (>= %d นาที): %d ตัว" % (THRESHOLD_MIN, len(stale)))
        return

    if not stale:
        return  # เงียบ — ไม่มี run ค้าง

    utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    lines = []
    for rid, title, started, mins in stale:
        code = ("import sqlite3;"
                "con = sqlite3.connect('/data/.config/OpenBot/openbot.db');"
                "con.execute(\"UPDATE workflow_runs SET status='stopped', ended_at='%s' "
                "WHERE run_id='%s' AND status='running'\");"
                "con.commit();" % (utc, rid))
        docker_py(code)
        lines.append("🔪 watchdog ตัด run ค้าง: [%s] เริ่ม %s UTC — ค้าง %d นาที → stopped"
                     % (str(title)[:40], str(started)[11:19], int(mins)))
    with open(KILL_LOG, "a", encoding="utf-8") as f:
        now_s = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        for l in lines:
            f.write("%s | %s\n" % (now_s, l))
    for l in lines:
        print(l)


if __name__ == "__main__":
    main()
