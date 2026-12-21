#!/usr/bin/env python3
"""AW Context Monitor — auto-reset pi session ของ AW เมื่อ context สะสมเกินเกณฑ์
3 เงื่อนไข trigger (ตรวจทุก 15 นาทีผ่าน cron, no_agent, 0 token):
  1) SIZE: ไฟล์ session ใหญ่สุด > 12MB — จากข้อมูลจริง 21 ธ.ค.: 20MB = prompt slot 101K tokens = ช้าจน run timeout ทุกครั้ง
  2) CAP: ผ่านไปแล้ว 6 ชม. นับจาก reset ล่าสุด และมี activity (session > 2MB) — กันลืม เก็บ cache สดอยู่แล้วไม่ยุ่งถ้าเล็ก
  3) TOKENS: cached tokens > 1M (เกณฑ์เดิม)
กติกา: ไม่ reset ระหว่างมี draft run วิ่ง (รอรอบหน้า) · งานค้างของ AW อยู่ใน HANDOFF.md ใน workspace ของ AW เอง (AW เขียน/ลบเองตามกฎใน task) — reset ได้ทุกเมื่อไม่หลุดงาน
state กันยิงซ้ำสำหรับเกณฑ์ TOKENS: จำ rowid ล่าสุดตอน reset
"""
import json, os, subprocess, sys, time
from datetime import datetime, timezone

AW_AGENT = "agent-7360ca6d-bc5a-4fcf-abe8-1abb6e591671"
WID = "e5967e35-3cbe-4a23-a3d3-c8dc6b471327"
CONTAINER = "openbot-real-openbot-1"
SESSION_DIR = f"/data/.pi/agent/sessions/--data-OpenBot-Agents-{AW_AGENT}--"
ARCHIVE_DIR = "/data/.pi/agent/sessions_archive"
THRESHOLD = 1_000_000
SIZE_LIMIT = 12 * 1024 * 1024   # 12MB
CAP_HOURS = 6
STATE = os.path.expanduser("~/.hermes/cache/aw_ctx_monitor.state.json")


def sh(*args, timeout=60):
    return subprocess.run(list(args), capture_output=True, text=True, timeout=timeout)


def db_rows(sql):
    code = ("import sqlite3,json;db=sqlite3.connect('/data/.config/OpenBot/openbot.db');"
            "db.row_factory=sqlite3.Row;"
            f"print(json.dumps([dict(x) for x in db.execute({sql!r})]))")
    r = sh("docker", "exec", CONTAINER, "python3", "-c", code)
    return json.loads(r.stdout or "[]")


def biggest_session():
    """(path, size_bytes) ของ session ใหญ่สุด หรือ (None, 0)"""
    code = (f"f=$(ls -S '{SESSION_DIR}'/*.jsonl 2>/dev/null | head -1); "
            f"[ -n \"$f\" ] && stat -c '%s %n' \"$f\" || true")
    r = sh("docker", "exec", CONTAINER, "sh", "-c", code)
    parts = r.stdout.strip().split(" ", 1)
    if len(parts) == 2 and parts[0].isdigit():
        return parts[1], int(parts[0])
    return None, 0


def draft_running():
    return bool(db_rows(f"SELECT number FROM workflow_runs WHERE workflow_id='{WID}' AND status='running'"))


def do_reset(rid, cached, reason):
    ts = time.strftime("%Y%m%d-%H%M%S")
    mv = sh("docker", "exec", CONTAINER, "sh", "-c",
            f"mkdir -p {ARCHIVE_DIR} && mv '{SESSION_DIR}' '{ARCHIVE_DIR}/{ts}-{AW_AGENT}'")
    if mv.returncode != 0:
        print(f"AW context reset FAIL: {mv.stderr.strip()[:120]}")
        sys.exit(1)
    st = {}
    if os.path.exists(STATE):
        try:
            st = json.load(open(STATE))
        except Exception:
            st = {}
    st["last_rowid"] = rid
    st["last_reset_ts"] = time.time()
    st["last_reset_reason"] = reason
    st["reset_at"] = time.strftime("%Y-%m-%dT%H:%M:%S+07:00", time.gmtime(time.time() + 7 * 3600))
    if cached:
        st["cached_at_reset"] = cached
    st["archived_to"] = f"{ARCHIVE_DIR}/{ts}-{AW_AGENT}"
    json.dump(st, open(STATE, "w"))
    print(f"🔄 AW context reset ({reason}) — archive sessions_archive/{ts} · run ถัดไป fresh · "
          f"งานค้างอยู่ใน HANDOFF.md (AW จะกลับมาเขียนต่อเอง)")


def main():
    st = {}
    if os.path.exists(STATE):
        try:
            st = json.load(open(STATE))
        except Exception:
            st = {}

    # --- 1) SIZE trigger ---
    spath, ssize = biggest_session()
    if ssize >= SIZE_LIMIT:
        if draft_running():
            print(f"session {ssize // 1024 // 1024}MB เกินเกณฑ์ แต่มี draft run วิ่งอยู่ — รอรอบหน้า")
            sys.exit(0)
        do_reset(st.get("last_rowid", 0), None, f"size {ssize // 1024 // 1024}MB ≥ 12MB")
        sys.exit(0)

    # --- 2) CAP trigger (6 ชม. + มี activity) ---
    lrt = st.get("last_reset_ts")
    if lrt and (time.time() - lrt) > CAP_HOURS * 3600 and ssize > 2 * 1024 * 1024:
        if draft_running():
            sys.exit(0)
        do_reset(st.get("last_rowid", 0), None, f"cap {CAP_HOURS}ชม. + session {ssize // 1024 // 1024}MB")
        sys.exit(0)

    # --- 3) TOKENS trigger (เกณฑ์เดิม 1M cached) ---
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
    if rid <= st.get("last_rowid", 0) or cached <= THRESHOLD:
        sys.exit(0)
    if draft_running():
        print(f"AW context {cached:,} เกินเกณฑ์ แต่มี draft run วิ่งอยู่ — รอรอบหน้า (ไม่ reset กลางงาน)")
        sys.exit(0)
    do_reset(rid, cached, f"cached {cached:,} ≥ 1M")


if __name__ == "__main__":
    main()
