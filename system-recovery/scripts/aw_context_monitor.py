#!/usr/bin/env python3
"""AW Context Monitor v3 — STOP_NOW design (owner 22 ธ.ค.: เกินเกณฑ์ = ตัดกลางทางได้ แต่ต้องส่งงานด้วย handoff)
3 เงื่อนไข trigger (ตรวจทุก 15 นาทีผ่าน cron): SIZE > 12MB · CAP 6 ชม.+activity · TOKENS cached > 1M
กลไกใหม่: เกินเกณฑ์ + run วิ่ง → เขียน /data/outbox/STOP_NOW-AW.md (AW มีกฎใน task: เจอไฟล์นี้ = เขียน HANDOFF.md
สรุปความคืบหน้าแล้วหยุดทำงานทันที) → รอบถัดไป run จบ → reset context + ลบ marker → drainer ยิง run ใหม่
(AW อ่าน HANDOFF เขียนต่อจากเดิม — งานไม่หาย ตัดได้ทันทีที่เกิน ไม่ต้องรอ 75 นาที)
state: last_rowid (กันยิงซ้ำ TOKENS) · stop_pending (กันเขียน marker ซ้ำ)
"""
import json, os, subprocess, sys, time

AW_AGENT = "agent-7360ca6d-bc5a-4fcf-abe8-1abb6e591671"
WID = "e5967e35-3cbe-4a23-a3d3-c8dc6b471327"
CONTAINER = "openbot-real-openbot-1"
# หา dir แบบ dynamic — pi respawn อาจเปลี่ยนรูปแบบชื่อได้ (หาตอนใช้ ไม่ใช่ตอน import)
def find_session_dir():
    code = "ls -d /data/.pi/agent/sessions/*" + AW_AGENT + "* 2>/dev/null | head -1"
    r = sh("docker", "exec", CONTAINER, "sh", "-c", code)
    return (r.stdout or "").strip()
ARCHIVE_DIR = "/data/.pi/agent/sessions_archive"
STOP_NOW = "/data/outbox/STOP_NOW-AW.md"
THRESHOLD = 1_000_000
SIZE_LIMIT = 12 * 1024 * 1024   # 12MB
CAP_HOURS = 6
STATE = os.path.expanduser("~/.hermes/cache/aw_ctx_monitor.state.json")
NOW = time.strftime("%H:%M")


def sh(*args, timeout=60):
    return subprocess.run(list(args), capture_output=True, text=True, timeout=timeout)


def db_rows(sql):
    code = ("import sqlite3,json;db=sqlite3.connect('/data/.config/OpenBot/openbot.db');"
            "db.row_factory=sqlite3.Row;"
            f"print(json.dumps([dict(x) for x in db.execute({sql!r})]))")
    r = sh("docker", "exec", CONTAINER, "python3", "-c", code)
    return json.loads(r.stdout or "[]")



def telegram_alert(msg):
    import urllib.request, urllib.parse, os as _os
    tok = None
    for line in io.open('/home/lifetofree/.hermes/.env', encoding='utf-8'):
        if line.startswith('TELEGRAM_BOT_TOKEN='):
            tok = line.split('=', 1)[1].strip().strip('"')
    if not tok:
        print("ไม่มี TELEGRAM_BOT_TOKEN — ข้าม alert"); return
    data = urllib.parse.urlencode({"chat_id": "8780418515", "text": msg}).encode()
    try:
        urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/sendMessage", data, timeout=15)
        print("alert ส่งแล้ว")
    except Exception as e:
        print("alert err:", str(e)[:80])

def biggest_session():
    code = (f"f=$(ls -S '{find_session_dir()}'/*.jsonl 2>/dev/null | head -1); "
            f"[ -n \\\"$f\\\" ] && stat -c '%s %n' \\\"$f\\\" || true")
    r = sh("docker", "exec", CONTAINER, "sh", "-c", code)
    parts = r.stdout.strip().split(" ", 1)
    if len(parts) == 2 and parts[0].isdigit():
        return parts[1], int(parts[0])
    return None, 0


def draft_running():
    return bool(db_rows(f"SELECT number FROM workflow_runs WHERE workflow_id='{WID}' AND status='running'"))


def write_stop_now(reason):
    r = sh("docker", "exec", CONTAINER, "sh", "-c",
           f"mkdir -p /data/outbox && echo 'หยุดทำงานตอนนี้: {reason} — เขียน HANDOFF.md สรุปความคืบหน้าก่อนหยุด' > {STOP_NOW} && cat {STOP_NOW}")
    ok = r.returncode == 0
    print(f"[{NOW}] {'✅' if ok else '❌'} เขียน STOP_NOW.md ({reason})" + (f": {r.stdout.strip()[:80]}" if ok else f": {r.stderr.strip()[:120]}"))
    return ok


def clear_stop_now():
    r = sh("docker", "exec", CONTAINER, "rm", "-f", STOP_NOW)
    print(f"[{NOW}] ลบ STOP_NOW.md (returncode {r.returncode})")


def load_state():
    if os.path.exists(STATE):
        try:
            return json.load(open(STATE))
        except Exception:
            pass
    return {}


def aw_busy():
    # ตรวจว่า AW กำลัง turn อยู่ไหม (slot local กำลังประมวลผล)
    try:
        KEY = io.open("/home/lifetofree/.unsloth/studio/auth/llama_api_key_f747525a520623a3", encoding='utf-8').read().strip()
        req = urllib.request.Request("http://127.0.0.1:39157/slots", headers={"Authorization": f"Bearer {KEY}"})
        slots = json.loads(urllib.request.urlopen(req, timeout=15).read())
        return any(s.get("is_processing") for s in slots)
    except Exception:
        return False  # ถ้าเช็คไม่ได้ ถือว่าว่าง (ไม่ defer)

def do_reset(rid, cached, reason):
    if aw_busy():
        print(f"DEFER reset [{reason}] — AW กำลัง turn อยู่ รอรอบถัดไป (กัน race ย้าย dir กลางทาง)")
        return
    if not find_session_dir():
        print(f"ไม่มี AW session dir ให้ reset ({reason}) — AW อยู่ระหว่าง session ใหม่ ข้ามได้")
        return
    ts = time.strftime("%Y%m%d-%H%M%S")
    mv = sh("docker", "exec", CONTAINER, "sh", "-c",
            f"mkdir -p {ARCHIVE_DIR} && mv '{find_session_dir()}' '{ARCHIVE_DIR}/{ts}-{AW_AGENT}'")
    if mv.returncode != 0:
        print(f"AW context reset FAIL: {mv.stderr.strip()[:120]}")
        sys.exit(1)
    clear_stop_now()
    st = load_state()
    st["last_rowid"] = rid
    st["last_reset_ts"] = time.time()
    st["last_reset_reason"] = reason
    st["reset_at"] = time.strftime("%Y-%m-%dT%H:%M:%S+07:00", time.gmtime(time.time() + 7 * 3600))
    st.pop("stop_pending", None)
    if cached:
        st["cached_at_reset"] = cached
    st["archived_to"] = f"{ARCHIVE_DIR}/{ts}-{AW_AGENT}"
    json.dump(st, open(STATE, "w"))
    print(f"🔄 AW context reset ({reason}) — archive sessions_archive/{ts} · run ถัดไป fresh · "
          f"งานค้างอยู่ใน HANDOFF.md (AW จะกลับมาเขียนต่อเอง)")


def request_stop(st, reason):
    """เกินเกณฑ์ + run วิ่ง → ส่ง STOP_NOW ครั้งเดียว (state กันซ้ำ)"""
    if write_stop_now(reason):
        st["stop_pending"] = reason
        st["stop_requested_at"] = time.time()
        json.dump(st, open(STATE, "w"))


def main():
    st = load_state()
    running = draft_running()
    pending = st.get("stop_pending")

    # --- 0) เคยขอ stop แล้ว + run จบแล้ว → reset + เคลียร์ marker ---
    if pending and not running:
        spath, ssize = biggest_session()
        do_reset(st.get("last_rowid", 0), None,
                 f"stop_pending [{pending}] + run จบ (session {ssize // 1024 // 1024}MB)")
        return
    if pending and running:
        print(f"[{NOW}] STOP_NOW ส่งไปแล้ว ({pending}) — รอ AW เขียน handoff และหยุด")
        return

    # --- 1) SIZE trigger ---
    spath, ssize = biggest_session()
    if ssize >= SIZE_LIMIT:
        if running:
            request_stop(st, f"size {ssize // 1024 // 1024}MB ≥ 12MB")
            return
        do_reset(st.get("last_rowid", 0), None, f"size {ssize // 1024 // 1024}MB ≥ 12MB")
        return

    # --- 2) CAP trigger (6 ชม. + activity) ---
    lrt = st.get("last_reset_ts")
    if lrt and (time.time() - lrt) > CAP_HOURS * 3600 and ssize > 2 * 1024 * 1024:
        if running:
            request_stop(st, f"cap {CAP_HOURS}ชม. + session {ssize // 1024 // 1024}MB")
            return
        do_reset(st.get("last_rowid", 0), None, f"cap {CAP_HOURS}ชม. + session {ssize // 1024 // 1024}MB")
        return

    # --- 3) TOKENS trigger (1M cached) ---
    rows = db_rows(f"SELECT rowid AS rid, tokens_json FROM agent_usage_records "
                   f"WHERE agent_id LIKE 'agent-7360ca6d%' ORDER BY rowid DESC LIMIT 1")
    if not rows:
        return
    rec = rows[0]
    try:
        tj = json.loads(rec["tokens_json"])
    except Exception:
        return
    cached = tj.get("cachedInput", 0)
    rid = rec.get("rid", 0)
    if rid <= st.get("last_rowid", 0) or cached <= THRESHOLD:
        return
    if running:
        request_stop(st, f"cached {cached:,} ≥ 1M")
        return
    do_reset(rid, cached, f"cached {cached:,} ≥ 1M")


if __name__ == "__main__":
    main()
