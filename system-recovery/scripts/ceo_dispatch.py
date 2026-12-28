#!/usr/bin/env python3
"""CEO-Dispatcher script (แทน routine ของ CEO ใน OpenBot)
เช็คคิวใน Notion ทุก 10 นาที (cron no_agent, 0 GLM) → เจองาน → ยิง webhook สั่ง workflow ทันที
- draft: เมื่อมี Research Topic เลือกแล้ว หรือ CD สถานะ 🔧/🔍 (รอแก้/รอตรวจ)
- copy:  เมื่อมี CD สถานะ 📥 (รอ copy)
- กันยิงซ้ำ: state file + ไม่ยิงถ้า workflow กำลังรันอยู่ + throttle 15 นาที/target
"""
import json, os, re, time, uuid, base64, hashlib, hmac, urllib.request

# ============ CONFIG (ใส่ secret สดจาก UI — ยังเป็น PLACEHOLDER = script จะไม่ยิง) ============
WEBHOOKS = {
    "draft": {
        # [28 ธ.ค. 2026] route เดิม 8092043a ถูกถอดไปจาก canvas (ยิงแล้ว 503 จาก relay) — ชี้ route ปัจจุบัน f627d42a (secret-in-URL แบบ 0.91)
        "url": "https://signal.openbot.run/v1/webhooks/f627d42a-519c-417e-91f6-f52544bcf4f6/xqCzlnVLdCXi6Dbs0ZFGSX4Ly4zys_7O4MJjGzvIY8E",
        "secret": "",
    },
    "copy": {
        "url": "https://signal.openbot.run/v1/webhooks/1234d51b-ef50-43a8-9d7d-dac220fe21c9",
        "secret": "whsec_nCD9FbmhjFHB7Ok4zYW5fqIQzyBLfLNvHbF/LzLpzqY=",
    },
    "image": {
        "url": "https://signal.openbot.run/v1/webhooks/388e64e7-d261-4b7a-9d1e-c2957ad23b2e",
        "secret": "whsec_e2txBCRmFdHoVC7PgnV26lBBvom8K6ZZye6rgC4K8pQ=",
    },
}
NOTION_TOKEN_FILE = os.path.expanduser("~/.hermes/.env")
DB_ID_DRAFTS = "3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520"
DB_ID_TOPICS = "427df8d8-8d8c-815e-98d1-e2f3f0bfb8df"
DRAFT_WORKFLOW_ID = "e5967e35-3cbe-4a23-a3d3-c8dc6b471327"
COPY_WORKFLOW_ID = "00df33cf-2644-44c0-9384-35d0de4f2916"
IMAGE_WORKFLOW_ID = "cd69f1db-49e7-467d-9c58-ffc3a36d0825"
STATE_FILE = os.path.expanduser("~/.hermes/cache/ceo_dispatch_state.json")
THROTTLE_S = 15 * 60
CONTAINER = "openbot-real-openbot-1"
# สถานะที่ถือว่า "มีงานรอ" (แก้ได้ตามสถานะจริงในตาราง)
TOPIC_GO_STATUSES = {"เลือกแล้ว", "อนุมัติ"}
DRAFT_REDO_STATUSES = {"🔧 แก้ตาม verdict", "🔍 Review"}
DRAFT_COPY_STATUSES = {"📥 รอ copy"}
# ===========================

def log(*a):
    print(time.strftime("%H:%M:%S"), *a)

def notion_token():
    env = open(NOTION_TOKEN_FILE).read()
    return re.search(r'NOTION_API_KEY\s*=\s*["\']?([^"\'\n]+)', env).group(1).strip()

def notion_query(db_id, token):
    out, cursor = [], None
    while True:
        payload = {"page_size": 100}
        if cursor:
            payload["start_cursor"] = cursor
        req = urllib.request.Request(
            f"https://api.notion.com/v1/databases/{db_id}/query",
            data=json.dumps(payload).encode(), method="POST",
            headers={"Authorization": f"Bearer {token}", "Notion-Version": "2022-06-28",
                     "Content-Type": "application/json"})
        d = json.load(urllib.request.urlopen(req, timeout=60))
        out += d["results"]
        if not d.get("has_more"):
            return [r for r in out if not r.get("archived")]
        cursor = d["next_cursor"]

def get_status(page):
    for v in page["properties"].values():
        if v.get("type") == "status" and v.get("status"):
            return v["status"]["name"]
        if v.get("type") == "select" and v.get("select"):
            return v["select"]["name"]
    return ""

def workflow_running(wf_id):
    try:
        r = subprocess_run(
            ["docker", "exec", CONTAINER, "python3", "-c",
             f"import sqlite3; c=sqlite3.connect('file:/data/.config/OpenBot/openbot.db?mode=ro',uri=True);"
             f"print(c.execute(\"SELECT COUNT(*) FROM workflow_runs WHERE workflow_id='{wf_id}' AND status='running'\").fetchone()[0])"])
        return r.strip() != "0"
    except Exception:
        return False

def subprocess_run(cmd):
    import subprocess
    return subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout.strip()

def fire(name, note):
    w = WEBHOOKS[name]
    if w.get("secret", "").startswith("PLACEHOLDER"):
        log(f"  ⏳ {name}: ยังรอ secret สด — ข้าม")
        return False
    payload = json.dumps({"source": "ceo-dispatcher-script", "data": {"note": note}, "ts": int(time.time())},
                         ensure_ascii=False)
    headers = {"Content-Type": "application/json"}
    if w.get("secret", "").startswith("whsec_"):
        # route แบบ signed (svix)
        msg_id = "msg_" + str(uuid.uuid4())
        ts = str(int(time.time()))
        key = base64.b64decode(w["secret"].split("whsec_")[1])
        sig = "v1," + base64.b64encode(hmac.new(key, f"{msg_id}.{ts}.{payload}".encode(), hashlib.sha256).digest()).decode()
        headers.update({"svix-id": msg_id, "svix-timestamp": ts, "svix-signature": sig})
    # route แบบ secret-in-URL = ยิงเปล่าได้ (secret อยู่ใน path)
    req = urllib.request.Request(w["url"], data=payload.encode("utf-8"), method="POST", headers=headers)
    try:
        r = urllib.request.urlopen(req, timeout=30)
        log(f"  ✅ {name}: HTTP {r.status} ({note})")
        return r.status == 200
    except Exception as e:
        log(f"  ❌ {name}: {e}")
        return False

def load_state():
    try:
        return json.load(open(STATE_FILE))
    except Exception:
        return {}

def save_state(s):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    json.dump(s, open(STATE_FILE, "w"))

def main():
    tok = notion_token()
    state = load_state()
    now = time.time()
    # ---- เช็คคิว ----
    topics = notion_query(DB_ID_TOPICS, tok)
    go_topics = sum(1 for p in topics if get_status(p) in TOPIC_GO_STATUSES)
    drafts = notion_query(DB_ID_DRAFTS, tok)
    redo = sum(1 for p in drafts if get_status(p) in DRAFT_REDO_STATUSES)
    wait_copy = sum(1 for p in drafts if get_status(p) in DRAFT_COPY_STATUSES)
    log(f"คิว: เลือกแล้ว={go_topics} · แก้/ตรวจ={redo} · รอ copy={wait_copy}")
    # ---- draft ----
    if (go_topics + redo) > 0:
        if workflow_running(DRAFT_WORKFLOW_ID):
            log("  draft: กำลังรันอยู่ — ไม่ยิง")
        elif now - state.get("draft", 0) >= THROTTLE_S:
            if fire("draft", f"queue: topics={go_topics} redo={redo}"):
                state["draft"] = now
        else:
            log("  draft: throttle — ไม่ยิง")
    # ---- copy ----
    if wait_copy > 0:
        if workflow_running(COPY_WORKFLOW_ID):
            log("  copy: กำลังรันอยู่ — ไม่ยิง")
        elif now - state.get("copy", 0) >= THROTTLE_S:
            if fire("copy", f"queue: wait_copy={wait_copy}"):
                state["copy"] = now
        else:
            log("  copy: throttle — ไม่ยิง")
    save_state(state)

if __name__ == "__main__":
    main()
