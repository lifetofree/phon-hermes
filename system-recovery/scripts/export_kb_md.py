#!/usr/bin/env python3
"""export_kb_md — ดึงตาราง Knowledge Base (Notion) แปลงเป็น markdown ใน ~/hermes-agent/kb/ แล้ว commit+push
ตาราง: 3c9df8d8-8d8c-81ac-ba5e-fa129e493638 (Title/Summary/Category/Tags/Source/Created/Updated/Status)
ใช้เมื่อไหร่: cron อาทิตย์ 11:30 (หลัง WP sync 10:00 + Notion sync 10:30) หรือพรสั่ง "อัป KB"
"""
import re, os, json, urllib.request, subprocess, sys, datetime

DB = "3c9df8d8-8d8c-81ac-ba5e-fa129e493638"
REPO = os.path.expanduser("~/hermes-agent")
KB_DIR = os.path.join(REPO, "kb")

def load_token():
    for p in (os.path.expanduser("~/.hermes/.env"),):
        if os.path.exists(p):
            for line in open(p, encoding="utf-8"):
                m = re.match(r"\s*(?:NOTION_API_KEY|NOTION_TOKEN)\s*=\s*(\S+)", line)
                if m:
                    return m.group(1).strip().strip("'\"")
    return None

def call(method, url, payload=None):
    tok = load_token()
    H = {"Authorization": f"Bearer {tok}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"}
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=H, method=method)
    return json.load(urllib.request.urlopen(req, timeout=30))

def slugify(t):
    s = t.strip().lower()
    s = re.sub(r"[^a-z0-9\u0e00-\u0e7f]+", "-", s)
    return s.strip("-")[:60] or "entry"

def main():
    rows, payload = [], {"page_size": 100}
    while True:
        d = call("POST", f"https://api.notion.com/v1/databases/{DB}/query", payload)
        rows += d.get("results", [])
        if not d.get("has_more"):
            break
        payload["start_cursor"] = d["next_cursor"]
    os.makedirs(KB_DIR, exist_ok=True)
    today = datetime.date.today().isoformat()
    written = 0
    index = ["# Knowledge Base — Gap Programmer", "", f"สแนปชอต: {today} · จำนวนแถว: {len(rows)}", ""]
    for r in rows:
        if r.get("archived"):
            continue
        p = r["properties"]
        def rt(key):
            v = p.get(key, {})
            return "".join(x.get("plain_text", "") for x in v.get("rich_text", []) or v.get("title", []) or [])
        title = (rt("Title") or "untitled").strip()
        summary = rt("Summary").strip()
        cat = (p.get("Category", {}).get("select") or {}).get("name", "")
        tags = ", ".join(x.get("name", "") for x in p.get("Tags", {}).get("multi_select", []))
        src = (p.get("Source", {}).get("url") or "").strip()
        st = (p.get("Status", {}).get("select") or {}).get("name", "")
        created = (p.get("Created", {}).get("date") or {}).get("start", "")
        slug = slugify(title)
        fn = os.path.join(KB_DIR, slug + ".md")
        md = (
            f"---\ntitle: {title}\nstatus: {st}\ncategory: {cat}\ntags: {tags}\n"
            f"source: {src}\ncreated: {created}\nupdated: {today}\n---\n\n"
            f"# {title}\n\n{summary}\n\n"
            f"- หมวด: {cat}\n- แท็ก: {tags}\n- แหล่งที่มา: {src}\n- สถานะ: {st}\n"
        )
        with open(fn, "w", encoding="utf-8") as fh:
            fh.write(md)
        written += 1
        index.append(f"- [{title}](./{slug}.md) — {cat} · {tags}")
    with open(os.path.join(KB_DIR, "README.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(index) + "\n")
    print(f"KB export: {written} แถว -> {KB_DIR}")
    # commit+push
    r = subprocess.run(["git", "-C", REPO, "add", "kb"], capture_output=True, text=True)
    r2 = subprocess.run(["git", "-C", REPO, "status", "--porcelain", "kb"], capture_output=True, text=True)
    if r2.stdout.strip():
        subprocess.run(["git", "-C", REPO, "commit", "-q", "-m", f"kb: markdown snapshot {today} ({written} entries)"], capture_output=True)
        p = subprocess.run(["git", "-C", REPO, "pull", "--rebase", "--autostash", "-q", "origin", "main"], capture_output=True, text=True)
        p2 = subprocess.run(["git", "-C", REPO, "push", "-q", "origin", "main"], capture_output=True, text=True)
        if p2.returncode == 0:
            print("git: committed + pushed")
        else:
            print("git push failed:", p2.stderr[:200])
            sys.exit(1)
    else:
        print("git: ไม่มีการเปลี่ยนแปลง")

if __name__ == "__main__":
    main()
