#!/usr/bin/env python3
"""Auto model failover / outage notifier for OpenBot content pipeline (cron no_agent job).

Checks the last 2 runs of copy/draft/image workflows. If BOTH failed on a
model-type error (usage limit / refused / quota / rate limit), prints a notice
(delivered to Telegram by cron). When FAILOVER_ENABLE=1, also switches that
workflow's agent nodes to the other model (antigravity <-> opencode big-pickle).

IMPORTANT: ALL free OpenCode models (big-pickle AND antigravity) share ONE quota
pool — switching between free models when the pool is exhausted is a no-op.
Auto-switch is disabled by default (set FAILOVER_ENABLE=1 to enable); notify-only
is the default mode. A recovery notice is printed when runs return to done.

Silent (exit 0, no output) when things are fine or the guard window is active.
State: ~/.hermes/scripts/model_failover.state.json
Cron: */10 * * * * no_agent, deliver telegram (watchdog pattern)
"""
import json
import os
import subprocess
import time

STATE_PATH = os.path.expanduser("~/.hermes/scripts/model_failover.state.json")
CONTAINER = "openbot-real-openbot-1"
MIN_SWITCH_GAP = 1800
NOTIFY_GAP = 3600
FAILOVER_ENABLE = os.environ.get("FAILOVER_ENABLE", "0") == "1"

WFS = {
    "00df33cf-2644-44c0-9384-35d0de4f2916": "copy",
    "e5967e35-3cbe-4a23-a3d3-c8dc6b471327": "draft",
    "cd69f1db-49e7-467d-9c58-ffc3a36d0825": "image",
}
MODEL_ERR = ("usage limit", "refused", "quota", "rate limit", "usage_limit")

BACKUP = {
    ("antigravity", "gemini-4-hydrogen"): ("opencode", "opencode/big-pickle"),
    ("opencode", "opencode/big-pickle"): ("antigravity", "gemini-4-hydrogen"),
}
DEFAULT_BACKUP = ("antigravity", "gemini-4-hydrogen")


def dq(sql, args=None):
    payload = json.dumps({"sql": sql, "args": args or []})
    cmd = ["docker", "exec", CONTAINER, "python3", "-c",
           "import sys,json;"
           "import sqlite3;d=json.load(sys.stdin);"
           "c=sqlite3.connect('file:/data/.config/OpenBot/openbot.db?mode=ro',uri=True);"
           "c.row_factory=sqlite3.Row;"
           "print(json.dumps([dict(x) for x in c.execute(d['sql'],d['args']).fetchall()],default=str))"]
    r = subprocess.run(cmd, input=payload, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[:200])
    return json.loads(r.stdout)


def dx(sql, args, bump_wid):
    payload = json.dumps({"sql": sql, "args": args, "wid": bump_wid})
    cmd = ["docker", "exec", CONTAINER, "python3", "-c",
           "import sys,json;"
           "import sqlite3;d=json.load(sys.stdin);"
           "c=sqlite3.connect('/data/.config/OpenBot/openbot.db',timeout=15);"
           "cur=c.cursor();cur.execute(d['sql'],d['args']);"
           "cur.execute(\"UPDATE workflows SET graph_revision=graph_revision+1, "
           "updated_at=strftime('%Y-%m-%dT%H:%M:%fZ','now') WHERE workflow_id=?\",(d['wid'],));"
           "c.commit();print('ok')"]
    r = subprocess.run(cmd, input=payload, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[:200])


def main():
    st = {"switches": {}, "outage_notify": {}}
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH, encoding="utf-8") as fh:
            st = json.load(fh)

    notices = []
    for wid, name in WFS.items():
        try:
            runs = dq("SELECT number,status,run_id,started_at FROM workflow_runs "
                      "WHERE workflow_id=? ORDER BY number DESC LIMIT 2", [wid])
        except Exception:
            continue
        if len(runs) < 2 or any(r["status"] != "failed" for r in runs):
            continue

        from datetime import datetime, timezone
        last_ts = datetime.fromisoformat(
            str(runs[0]["started_at"]).replace("Z", "+00:00")).timestamp()
        if last_ts < st["switches"].get(wid, 0):
            continue

        errs = []
        for r in runs:
            for s in dq("SELECT error FROM workflow_steps WHERE run_id=? AND status='failed'",
                        [r["run_id"]]):
                if s["error"]:
                    errs.append(str(s["error"]))
        if not errs or not all(any(m in e.lower() for m in MODEL_ERR) for e in errs):
            continue

        key = "outage_notify"
        if time.time() - st.get(key, {}).get(wid, 0) < NOTIFY_GAP:
            continue
        st.setdefault(key, {})[wid] = time.time()

        if FAILOVER_ENABLE:
            agents = dq("SELECT node_id, fields_json FROM workflow_nodes "
                        "WHERE workflow_id=? AND kind='agent'", [wid])
            for a in agents:
                f = json.loads(a["fields_json"])
                key2 = (f.get("provider"), f.get("model"))
                bp = BACKUP.get(key2, DEFAULT_BACKUP)
                f["provider"], f["model"] = bp
                dx("UPDATE workflow_nodes SET fields_json=? WHERE node_id=?",
                   [json.dumps(f, ensure_ascii=False, separators=(",", ":")), a["node_id"]], wid)
            notices.append(f"🔄 auto-failover [{name}]: switched to backup model")
        else:
            notices.append(
                f"🔴 pipeline [{name}]: runs #{runs[0]['number']} & #{runs[1]['number']} failed "
                f"with model errors — check quota or switch model manually")

    if notices:
        print("  |  ".join(notices))
        with open(STATE_PATH, "w", encoding="utf-8") as fh:
            json.dump(st, fh)
        return

    cleared = False
    for wid, name in WFS.items():
        try:
            runs = dq("SELECT number,status FROM workflow_runs WHERE workflow_id=? "
                      "ORDER BY number DESC LIMIT 1", [wid])
        except Exception:
            continue
        if runs and runs[0]["status"] == "done" and st.get("outage_notify", {}).get(wid):
            st["outage_notify"][wid] = 0
            cleared = True
    if cleared:
        with open(STATE_PATH, "w", encoding="utf-8") as fh:
            json.dump(st, fh)
        print("✅ pipeline recovered — quota reset or model restored")


if __name__ == "__main__":
    main()
