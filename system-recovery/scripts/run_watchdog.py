#!/usr/bin/env python3
"""OpenBot run watchdog — ตัด run ค้างเกิน 45 นาที (สถานะ running แต่ไม่จบ)
รันทุก 5 นาทีผ่าน cron no_agent (0 GLM) · เงียบเมื่อไม่มีอะไรต้องตัด
KILL ได้ = print 1 บรรทัด + append log + ส่ง TG (ถ้ามี bot token)
"""
import sqlite3, datetime, json, os, urllib.request

CONTAINER = "openbot-real-openbot-1"
THRESHOLD_MIN = 45
KILL_LOG = os.path.expanduser("~/hermes-agent/watchdog-kills.log")

def docker_python(code):
    import subprocess
    return subprocess.run(["docker", "exec", CONTAINER, "python3", "-c", code],
                          capture_output=True, text=True, timeout=60).stdout.strip()

def tg_notify(text):
    try:
        env = open(os.path.expanduser("~/.hermes/.env")).read()
        m = __import__("re").search(r'TELEGRAM_BOT_TOKEN\s*=\s*["\']?([^"\'\n]+)', env)
        if not m:
            return
        tok = m.group(1).strip()
        chat = "8780418515"
        data = json.dumps({"chat_id": chat, "text": text, "disable_notification": True}).encode()
        req = urllib.request.Request(f"https://api.telegram.org/bot{tok}/sendMessage",
                                     data=data, headers={"Content-Type": "application/json"}, method="POST")
        urllib.request.urlopen(req, timeout=15)
    except Exception:
        pass  # notify เท่าที่ทำได้ ไม่ fail งานหลัก

def main():
    code = f"""
import json
con = sqlite3.connect("file:/data/.config/OpenBot/openbot.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row
cur = con.cursor()
rows = cur.execute("""
    code += '''"SELECT r.run_id, w.title, r.started_at FROM workflow_runs r JOIN workflows w ON w.workflow_id=r.workflow_id WHERE r.status='running'"'''.encode().decode()
    code += f""".fetchall()
import datetime, time
now = datetime.datetime.now(datetime.timezone.utc)
stale = []
for r in rows:
    try:
        st = datetime.datetime.fromisoformat(r['started_at'].replace('Z','+00:00'))
        mins = (now - st).total_seconds()/60
        if mins >= {THRESHOLD_MIN}:
            stale.append((r['run_id'], r['title'], r['started_at'], mins))
    except Exception:
        pass
print(json.dumps(stale))
con.close()
"""
    out = docker_python(code)
    try:
        stale = json.loads(out)
    except Exception:
        return  # อ่าน db ไม่ได้ — ปล่อยรอบหน้า
    if not stale:
        return  # เงียบ — ไม่มี run ค้าง
    con = sqlite3.connect("/tmp/openbot_wd.db")  # dummy guard (ไม่ใช้)
    # แก้ db จริงผ่าน docker
    utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    fix_code = "import sqlite3, datetime\ncon = sqlite3.connect('/data/.config/OpenBot/openbot.db')\ncur = con.cursor()\n"
    fix_code += "utc = '" + utc + "'\n"
    killed = []
    for rid, title, started, mins in stale:
        fix_code += f"cur.execute(\"UPDATE workflow_runs SET status='stopped', ended_at=?, updated_at=? WHERE run_id=?\", (utc, utc, '{rid}'))\n"
        killed.append((title, started, int(mins)))
    fix_code += "con.commit()\nprint('done')"
    fix_code = fix_code.replace("import sqlite3, datetime\ncon", "import sqlite3\ncon")
    r2 = docker_python(fix_code)
    if "done" not in r2:
        return
    lines = []
    for title, started, mins in killed:
        line = f"🔪 watchdog ตัด run ค้าง: [{title}] เริ่ม {started[11:19]} UTC — ค้าง {mins} นาที → stopped"
        lines.append(line)
    msg = "\n".join(lines)
    print(msg)
    with open(KILL_LOG, "a", encoding="utf-8") as f:
        for l in lines:
            f.write(datetime.datetime.now().isoformat() + " " + l + "\n")
    tg_notify("⚠️ OpenBot watchdog:\n" + msg)

main()
