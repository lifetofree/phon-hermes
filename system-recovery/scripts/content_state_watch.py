#!/usr/bin/env python3
"""Watch pipeline DBs for STATUS TRANSITIONS and new pages (cron no_agent job).

Reports (prints, delivered verbatim to Telegram):
- Content Drafts (3ccdf8d8-...): Status changes (e.g. ✍️ -> 🔍 -> 🧬 -> 🏁 -> ✅) and new pages.
- Research Topics (427df8d8-...): Status changes (รอเลือก -> เลือกแล้ว = เข้าคิวเขียน, ตัด, ส่งเขียนแล้ว).

Silent (exit 0, no output) when nothing changed. Baseline run records state silently.
State: ~/.hermes/scripts/content_state_watch.state.json
"""
import glob
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

STATE_PATH = os.path.expanduser("~/.hermes/scripts/content_state_watch.state.json")
ENV_FILES = ("~/.hermes/.env", "~/hermes-agent/.env")
DBS = {
    "3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520": "Drafts",
    "427df8d8-8d8c-815e-98d1-e2f3f0bfb8df": "Topics",
    "303df8d8-8d8c-8013-baa1-c2fd25e7c9a5": "GP-Content",
}
COVERS_DIR = os.path.expanduser("~/hermes-agent/content-study/watchdog-inbox/covers")
WINDOW_MIN = 30          # look at pages edited in the last 30 min
MAX_LINES = 5            # cap per run so a burst never floods Telegram


def load_token():
    for path in ENV_FILES:
        p = os.path.expanduser(path)
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8") as fh:
            for line in fh:
                m = re.match(r"\s*(?:NOTION_API_KEY|NOTION_TOKEN)\s*=\s*(\S+)", line)
                if m:
                    return m.group(1).strip().strip("'\"")
    return None


def query_recent(token, db_id, since_iso):
    body = json.dumps({
        "filter": {"timestamp": "last_edited_time", "last_edited_time": {"on_or_after": since_iso}},
        "page_size": 20,
    }).encode()
    req = urllib.request.Request(
        f"https://api.notion.com/v1/databases/{db_id}/query", data=body,
        headers={"Authorization": f"Bearer {token}", "Notion-Version": "2022-06-28",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def page_name(props):
    for key in ("Name", "Title", "Headline", "หัวข้อ"):
        v = props.get(key)
        if v and v.get("type") == "title":
            return "".join(t.get("plain_text", "") for t in v.get("title", []))
    return "?"


def page_status(props):
    for key in ("Status", "สถานะ"):
        v = props.get(key)
        if v and v.get("type") == "select":
            sel = v.get("select")
            return sel.get("name") if sel else "(ว่าง)"
    return "(ไม่มี Status)"


def main():
    token = load_token()
    if not token:
        print("content_state_watch: ไม่พบ NOTION_API_KEY")
        sys.exit(1)
    baseline = not os.path.exists(STATE_PATH)   # first run ever: record silently
    state = {}
    if not baseline:
        with open(STATE_PATH, encoding="utf-8") as fh:
            state = json.load(fh)

    since = (datetime.now(timezone.utc) - timedelta(minutes=WINDOW_MIN)).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = []
    new_state = dict(state)
    for db_id, label in DBS.items():
        try:
            data = query_recent(token, db_id, since)
        except Exception as exc:
            # transient API flap: fail loudly enough for cron history, suppress delivery
            print(f"content_state_watch: query {label} failed: {exc}")
            sys.exit(1)
        for row in data.get("results", []):
            pid = row["id"]
            name = page_name(row.get("properties", {}))
            status = page_status(row.get("properties", {}))
            old = state.get(pid)
            new_state[pid] = {"status": status, "name": name, "db": label,
                              "edited": row.get("last_edited_time", "")}
            if baseline:
                continue
            if old is None:
                created = row.get("created_time", "")
                try:
                    age_h = (datetime.now(timezone.utc)
                             - datetime.fromisoformat(created.replace("Z", "+00:00"))).total_seconds() / 3600
                except Exception:
                    age_h = 0
                if age_h > 24:
                    pass  # แถวเก่าที่แค่โดนแก้ format/normalize (first-seen) — เงียบ ไม่ ping
                else:
                    lines.append(f"🆕 [{label}] {name[:60]} — {status}")
            elif old.get("status") != status:
                lines.append(f"📄 [{label}] {name[:60]} : {old.get('status')} → {status}")

    # ปกเจนใหม่ (ไฟล์ .png ที่ mtime อยู่ใน window) — ping ครั้งเดียวต่อไฟล์
    if os.path.isdir(COVERS_DIR):
        for png in glob.glob(os.path.join(COVERS_DIR, "*.png")):
            mt = os.path.getmtime(png)
            if mt >= datetime.now(timezone.utc).timestamp() - WINDOW_MIN * 60:
                key = "cover:" + os.path.basename(png)
                if key not in new_state:
                    new_state[key] = {"status": "cover", "name": os.path.basename(png), "db": "covers",
                                      "edited": datetime.fromtimestamp(mt, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
                    if not baseline:
                        lines.append(f"🖼️ ปกเจนแล้ว: {os.path.basename(png)}")

    with open(STATE_PATH, "w", encoding="utf-8") as fh:
        json.dump(new_state, fh, ensure_ascii=False, indent=0)

    if not lines:
        sys.exit(0)
    # prune state file occasionally (keep 300 most recent entries)
    if len(new_state) > 300:
        keep = sorted(new_state.items(), key=lambda kv: kv[1].get("edited", ""), reverse=True)[:300]
        with open(STATE_PATH, "w", encoding="utf-8") as fh:
            json.dump(dict(keep), fh, ensure_ascii=False, indent=0)
    for line in lines[:MAX_LINES]:
        print(line)
    extra = len(lines) - MAX_LINES
    if extra > 0:
        print(f"…และอีก {extra} รายการ")


if __name__ == "__main__":
    main()
