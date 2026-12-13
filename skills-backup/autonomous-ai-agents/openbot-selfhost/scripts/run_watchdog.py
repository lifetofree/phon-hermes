#!/usr/bin/env python3
"""OpenBot run watchdog — stop workflow_runs stuck in 'running' beyond the
threshold (45 min). Runs every 5 min via Hermes cron (no_agent, 0 GLM).
Silent when nothing is stuck; prints one line per kill and appends the kill
log (~/hermes-agent/watchdog-kills.log) — surface kills via the 08:00 report.
Register: cron id runwatch01, schedule */5 * * * *, deliver local.
"""
import sqlite3, datetime, json, os, subprocess

CONTAINER = "openbot-real-openbot-1"
THRESHOLD_MIN = 45
KILL_LOG = os.path.expanduser("~/hermes-agent/watchdog-kills.log")


def docker_python(code):
    return subprocess.run(["docker", "exec", CONTAINER, "python3", "-c", code],
                          capture_output=True, text=True, timeout=60).stdout.strip()


def main():
    list_code = (
        "import json, datetime\n"
        "con = sqlite3.connect('file:/data/.config/OpenBot/openbot.db?mode=ro', uri=True)\n"
        "con.row_factory = sqlite3.Row\n"
        "cur = con.cursor()\n"
        "rows = cur.execute('SELECT r.run_id, w.title, r.started_at FROM workflow_runs r '
        "JOIN workflows w ON w.workflow_id=r.workflow_id WHERE r.status=\"running\"').fetchall()\n"
        "now = datetime.datetime.now(datetime.timezone.utc)\n"
        "stale = []\n"
        "for r in rows:\n"
        "    st = datetime.datetime.fromisoformat(r['started_at'].replace('Z', '+00:00'))\n"
        "    mins = (now - st).total_seconds() / 60\n"
        f"    if mins >= {THRESHOLD_MIN}: stale.append([r['run_id'], r['title'], r['started_at'], int(mins)])\n"
        "print(json.dumps(stale))\n"
        "con.close()\n"
    )
    try:
        stale = json.loads(docker_python(list_code))
    except Exception:
        return  # unreadable this round — retry next tick
    if not stale:
        return  # quiet: nothing stuck

    utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    fix = ("import sqlite3\n"
           "con = sqlite3.connect('/data/.config/OpenBot/openbot.db')\n"
           "cur = con.cursor()\n"
           f"utc = {utc!r}\n")
    for rid, _title, _started, _mins in stale:
        fix += (f"cur.execute(\"UPDATE workflow_runs SET status='stopped', ended_at=?, updated_at=? "
                f"WHERE run_id=?\", (utc, utc, {rid!r}))\n")
    fix += "con.commit()\nprint('done')\n"
    if "done" not in docker_python(fix):
        return

    now = datetime.datetime.now().isoformat()
    with open(KILL_LOG, "a", encoding="utf-8") as f:
        for _rid, title, started, mins in stale:
            line = f"{now} watchdog stop: [{title}] started {started[11:19]} UTC — stuck {mins} min -> stopped"
            f.write(line + "\n")
            print(line)


main()
