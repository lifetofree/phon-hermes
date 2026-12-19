#!/usr/bin/env python3
"""AW Context Monitor — auto-reset pi session ของ AW เมื่อ context สะสมเกินเกณฑ์
- อ่าน cached tokens ล่าสุดของ AW (agent-7360ca6d) จาก OpenBot db
- เกิน THRESHOLD (1M) และไม่มี content-draft run กำลังวิ่ง → archive pi session ของ AW (run ถัดไปเริ่ม fresh)
- state กันยิงซ้ำ: จำ rowid ล่าสุดตอน reset — ต้องมี usage record ใหม่กว่านั้นจึงพิจารณาอีก
- ออกแบบ no_agent: ไม่เรียก LLM ทั้งหมด (0 token) — พิมพ์ output เฉพาะเมื่อทำงาน/ผิดพลาด (cron เงียบเมื่อไม่มีเหตุการณ์)
"""
import json, os, subprocess, sys, time

AW_AGENT = "agent-7360ca6d-bc5a-4fcf-abe8-1abb6e591671"
WID = "e5967e35-3cbe-4a23-a3d3-c8dc6b471327"
CONTAINER = "openbot-real-openbot-1"
SESSION_DIR = f"/data/.pi/agent/sessions/--data-OpenBot-Agents-{AW_AGENT}--"
ARCHIVE_DIR = "/data/.pi/agent/sessions_archive"
THRESHOLD = 1_000_000
STATE = os.path.expanduser("~/.hermes/cache/aw_ctx_monitor.state.json")


def sh(*args, timeout=60):
    return subprocess.run(list(args), capture_output=True, text=True, timeout=timeout)


def db_rows(sql):
    code = ("import sqlite3,json;db=sqlite3.connect('/data/.config/OpenBot/openbot.db');"
            "db.row_factory=sqlite3.Row;"
            f"print(json.dumps([dict(x) for x in db.execute({sql!r})]))")
    r = sh("docker", "exec", CONTAINER, "python3", "-c", code)
    return json.loads(r.stdout or "[]")


def main():
    rows = db_rows(f"SELECT rowid AS rid, tokens_json FROM agent_usage_records "
                   f"WHERE agent_id LIKE 'agent-7360ca6d%' ORDER BY rowid DESC LIMIT 1")
    if not rows:
        sys.exit(0)
    rec = rows[0]
    try:
        tj = json.loads(rec["tokens_json"])
    except Exception:
        sys.exit(0)
    cached = tj.get("cachedInput", 0)
    rid = rec.get("rid", 0)

    st = {}
    if os.path.exists(STATE):
        try:
            st = json.load(open(STATE))
        except Exception:
            st = {}
    # กันยิงซ้ำ: ต้องมี usage record ใหม่กว่า rowid ตอน reset ล่าสุด
    if rid <= st.get("last_rowid", 0):
        sys.exit(0)
    if cached <= THRESHOLD:
        sys.exit(0)

    # ตรวจ: ห้าม reset ระหว่างมี content-draft run วิ่งอยู่
    running = db_rows(f"SELECT number FROM workflow_runs WHERE workflow_id='{WID}' AND status='running'")
    if running:
        print(f"AW context {cached:,} เกินเกณฑ์ แต่มี draft run #{running[0]['number']} วิ่งอยู่ — รอรอบหน้า (ไม่ reset กลางงาน)")
        sys.exit(0)

    # reset: archive session dir ของ AW
    ts = time.strftime("%Y%m%d-%H%M%S")
    mv = sh("docker", "exec", CONTAINER, "sh", "-c",
            f"mkdir -p {ARCHIVE_DIR} && mv '{SESSION_DIR}' '{ARCHIVE_DIR}/{ts}-{AW_AGENT}'")
    if mv.returncode != 0:
        print(f"AW context reset FAIL: {mv.stderr.strip()[:120]}")
        sys.exit(1)

    st["last_rowid"] = rid
    st["reset_at"] = time.strftime("%Y-%m-%dT%H:%M:%S+07:00", time.gmtime(time.time() + 7 * 3600))
    st["cached_at_reset"] = cached
    st["archived_to"] = f"{ARCHIVE_DIR}/{ts}-{AW_AGENT}"
    json.dump(st, open(STATE, "w"))
    print(f"🔄 AW context reset อัตโนมัติ — session สะสม {cached:,} tokens เกินเกณฑ์ 1M → "
          f"archive ไป sessions_archive/{ts} · run ถัดไปของ AW เริ่ม fresh (เร็วขึ้น) · ความรู้ปลอดภัย (อยู่ใน playbook/lessons/tasks)")


if __name__ == "__main__":
    main()
