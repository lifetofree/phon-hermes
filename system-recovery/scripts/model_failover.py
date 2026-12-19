#!/usr/bin/env python3
"""Auto model failover for OpenBot content pipeline (cron no_agent job).

Checks the last 2 runs of copy/draft/image workflows. If BOTH failed on a
model-type error (usage limit / refused / quota / rate limit), switches that
workflow's agent nodes to the other model (antigravity <-> opencode big-pickle),
bumps graph_revision, and prints a notice (delivered to Telegram by cron).

Silent (exit 0, no output) when things are fine or the guard window is active.
State: ~/.hermes/scripts/model_failover.state.json
"""
import json
import os
import subprocess
import time

STATE_PATH = os.path.expanduser("~/.hermes/scripts/model_failover.state.json")
CONTAINER = "openbot-real-openbot-1"
MIN_SWITCH_GAP = 1800  # seconds between switches per workflow

WFS = {
    "00df33cf-2644-44c0-9384-35d0de4f2916": "copy",
    "e5967e35-3cbe-4a23-a3d3-c8dc6b471327": "draft",
    "cd69f1db-49e7-467d-9c58-ffc3a36d0825": "image",
}
MODEL_ERR = ("usage limit", "refused", "quota", "rate limit", "usage_limit", "429", "resource_exhausted")

# โซ่ backup (10 ธ.ค.): หลัก = pi/gemini-acct1 (ถังฟรีใหม่ของพร) -> สำรอง = antigravity (ถังเดิม คนละถัง) -> แจ้งพร
# ทุกทางฟรี — ไม่มีการใช้เงินในการสลับอัตโนมัติ
BACKUP_CHAIN = [
    ("antigravity", "gemini-4-hydrogen"),          # สำรอง 1: ถัง OpenCode เดิม
    ("pi", "gemini-acct1/gemini-3.5-flash-lite"),  # หลัก: ถัง Gemini ของพร
]

CHECK = r'''
import sqlite3, json, sys
wid = sys.argv[1]
c = sqlite3.connect('file:/data/.config/OpenBot/openbot.db?mode=ro', uri=True)
c.row_factory = sqlite3.Row
runs = [dict(x) for x in c.execute(
    "SELECT number,status,run_id,started_at FROM workflow_runs WHERE workflow_id=? ORDER BY number DESC LIMIT 2", (wid,))]
errs = []
for r in runs:
    for s in c.execute("SELECT error FROM workflow_steps WHERE run_id=? AND status='failed'", (r["run_id"],)):
        if s["error"]: errs.append(str(s["error"]))
print(json.dumps({"runs": runs, "errs": errs}))
'''

SWITCH = r'''
import sqlite3, json, sys
wid = sys.argv[1]; to_prov = sys.argv[2]; to_model = sys.argv[3]
c = sqlite3.connect('/data/.config/OpenBot/openbot.db', timeout=15)
c.row_factory = sqlite3.Row
n = 0
for a in c.execute("SELECT node_id, fields_json FROM workflow_nodes WHERE workflow_id=? AND kind='agent'", (wid,)).fetchall():
    f = json.loads(a["fields_json"])
    if (f.get("provider"), f.get("model")) == (to_prov, to_model):
        continue
    f["provider"], f["model"] = to_prov, to_model
    c.execute("UPDATE workflow_nodes SET fields_json=? WHERE node_id=?",
              (json.dumps(f, ensure_ascii=False, separators=(",", ":")), a["node_id"]))
    n += 1
c.execute("UPDATE workflows SET graph_revision=graph_revision+1, updated_at=strftime('%Y-%m-%dT%H:%M:%fZ','now') WHERE workflow_id=?", (wid,))
c.commit()
print(n)
'''


def dexec(script, args):
    r = subprocess.run(["docker", "exec", CONTAINER, "python3", "-c", script] + args,
                       capture_output=True, text=True, timeout=90)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout)[:250])
    return r.stdout.strip()


def main():
    st = {"switches": {}}
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH, encoding="utf-8") as fh:
            st = json.load(fh)

    notices = []
    for wid, name in WFS.items():
        try:
            info = json.loads(dexec(CHECK, [wid]))
        except Exception as e:
            notices.append(f"⚠️ failover-check [{name}]: {e}")
            continue
        runs = info["runs"]
        if len(runs) < 2 or any(r["status"] != "failed" for r in runs):
            continue
        # นับเฉพาะ run ที่ล้ม "หลัง" การสลับครั้งล่าสุด (failures เก่าก่อนสลับ = ไม่นับ)
        from datetime import datetime, timezone
        last_ts = datetime.fromisoformat(str(runs[0]["started_at"]).replace("Z", "+00:00")).timestamp()
        if last_ts < st["switches"].get(wid, 0):
            continue
        errs = info["errs"]
        if not errs or not all(any(m in e.lower() for m in MODEL_ERR) for e in errs):
            continue

        # แจ้งครั้งเดียวต่อ outage (เว้น 60 นาที) — การสลับเองต้องเปิด FAILOVER_ENABLE=1
        sw = st.get("outage_notify", {}).get(wid, 0)
        if time.time() - sw < 3600:
            continue
        st.setdefault("outage_notify", {})[wid] = time.time()
        with open(STATE_PATH, "w", encoding="utf-8") as fh:
            json.dump(st, fh)
        notices.append(
            f"🔴 pipeline [{name}]: run #{runs[0]['number']} & #{runs[1]['number']} ล้มด้วย error โมเดลต่อเนื่อง "
            f"(ล่าสุด: {errs[0][:80]}...) — ถ้าเป็นโควตาฟรีต้องรอ reset หรือเติม Go key")

    if notices:
        print("  |  ".join(notices))
        return

    # รีเซ็ตสถานะ outage เมื่อกลับมาปกติ
    cleared = False
    for wid, name in WFS.items():
        try:
            info = json.loads(dexec(CHECK, [wid]))
        except Exception:
            continue
        runs = info["runs"]
        if runs and runs[0]["status"] == "done" and st.get("outage_notify", {}).get(wid):
            st["outage_notify"][wid] = 0
            cleared = True
    if cleared:
        with open(STATE_PATH, "w", encoding="utf-8") as fh:
            json.dump(st, fh)
        print("✅ pipeline กลับมาปกติแล้ว (quota reset / โมเดลหาย)")


if __name__ == "__main__":
    main()
