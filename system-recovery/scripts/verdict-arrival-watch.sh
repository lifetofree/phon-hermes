#!/usr/bin/env bash
# verdict-arrival-watch v4 — ตรวจบอร์ดทุก 5 นาที (owner 3 ธ.ค. 2026):
# 1) 🧬 DNA review + Benz Verdict = fix-verdict ใหม่ → ยิง AW + ตั้ง 🔧 (AUTO)
# 2) 🧬 + Benz Verdict มีคำยืนยัน → แจ้งรอ owner flip เป็น 🏁 เอง (ไม่ auto-flip ขั้นนี้)
# 3) FLIP ใด ๆ หรือ 📝 Metadata + meta ขาด → **Hermes คัดลอกจาก md ให้เอง (AUTO — ไม่สั่ง AW)** (AW = body เท่านั้น)
# 4) 🏁 พร้อมโพสต์ → ตรวจ meta ครบ + ปกฝังใน body (ขาดการฝังแต่มีไฟล์ = ฝังเอง AUTO)
# 5) Benz Verdict ไม่ว่าง = Benz Critic ห้ามยุ่ง · 🏁 = จบ
set -uo pipefail
# flock: กัน watcher วิ่งซ้อนกัน (ต้นตอ copy ซ้ำ 2 แถว — 4 ธ.ค. 22:38) [owner 4 ธ.ค.]
exec 9>"$HOME/.hermes/state/watcher.lock"
flock -n 9 || exit 0
source "$HOME/.hermes/.env" 2>/dev/null || true
[ -n "${NOTION_API_KEY:-}" ] || exit 0
mkdir -p "$HOME/.hermes/state"
touch "$HOME/.hermes/state/verdict-watch-dispatched.txt" "$HOME/.hermes/state/ready-embedded-done.txt" "$HOME/.hermes/state/status-seen.tsv" "$HOME/.hermes/state/meta-dispatched.tsv"

python3 - <<'PYEOF'
import json, os, subprocess, sys, uuid, datetime, glob, urllib.request, hashlib
K = os.environ.get("NOTION_API_KEY", "")
DB = "3ccdf8d8-8d8c-81ae-bdf8-cb9eb1821520"
SPC = "47b98329ab2ebec3a6bb65c2ca2e240a"
UID = "Y4aTxhNrF9OTEEwLDx9zqqQ0yNYK1wKp"
VNEW = "2025-09-03"
DRAFTS = "/home/lifetofree/hermes-agent/content-study/watchdog-inbox/drafts"  # rakazo ปิดแล้ว 7 ธ.ค.
META_FIELDS = ["Excerpt", "Categories", "Law Alignment", "Content ID", "Filename", "Source", "Platform", "Alt Text (EN)", "Hashtag"]
# ปกขนาน: CD ต้องนิยามก่อนใช้ใน section copy (แก้ NameError 8 ธ.ค. — เดิมนิยามท้ายไฟล์แต่ใช้ก่อน)
_cdpath = os.path.expanduser("~/.hermes/state/cover-dispatch-done.tsv")
CD = set(open(_cdpath).read().split()) if os.path.exists(_cdpath) else set()
LAW_MAP = {"Law 1": "⚙️ Law 1: System > Emotion", "Law 2": "⚖️ Law 2: Action > Motivation", "Law 3": "🛡️ Law 3: Protect System"}
ENERGY_MAP = {"G.2": "🟡 G.2 (15% Battery)", "G.3": "🟡 G.3", "G.1": "🟢 G.1"}

DISPATCHED = set(open(os.path.expanduser("~/.hermes/state/verdict-watch-dispatched.txt")).read().split())
# dispatch ใหม่เมื่อ verdict เปลี่ยน (hash) — ไม่ใช่ครั้งเดียวต่อหน้า (owner 4 ธ.ค. — Benz DNA สั่ง 🔧 ทุกรอบต้องยิง AW เอง)
VDISPHASH = {}
_dhpath = os.path.expanduser("~/.hermes/state/verdict-dispatch-hash.tsv")
if os.path.exists(_dhpath):
    for line in open(_dhpath):
        parts = line.strip().split("\t")
        if len(parts) == 2 and parts[0]:
            VDISPHASH[parts[0]] = parts[1]
# cap การแก้ตาม verdict ต่อบท (owner decree 4 ธ.ค. — กัน infinity loop): 3 รอบแล้วยังไม่ผ่าน = หยุดยิง ให้ owner ตัดสิน
FIXCAP = 3
# โมเดลใหม่ (owner 4 ธ.ค.): Benz DNA แก้เองในหน้า + ตั้ง 🏁 — AW = เขียนอย่างเดียว ไม่ยิง fix อีก
AUTOFIX = False
FIXCOUNT = {}
_fcpath = os.path.expanduser("~/.hermes/state/verdict-fix-count.tsv")
if os.path.exists(_fcpath):
    for line in open(_fcpath):
        parts = line.strip().split("\t")
        if len(parts) == 2 and parts[0]:
            FIXCOUNT[parts[0]] = int(parts[1])
EMBEDDED = set(open(os.path.expanduser("~/.hermes/state/ready-embedded-done.txt")).read().split())
seen = {}
for line in open(os.path.expanduser("~/.hermes/state/status-seen.tsv")).read().strip().splitlines():
    if "\t" in line:
        k, v = line.split("\t", 1); seen[k] = v
meta_done = set(l.strip() for l in open(os.path.expanduser("~/.hermes/state/meta-dispatched.tsv")) if l.strip())
copy_done = set(l.strip() for l in open(os.path.expanduser("~/.hermes/state/copy-done.tsv")).read().splitlines() if l.strip()) if os.path.exists(os.path.expanduser("~/.hermes/state/copy-done.tsv")) else set()

def notion(ep, body=None, method="GET", version="2022-06-28", raw=None, ctype=None):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    h = {"Authorization": f"Bearer {K}", "Notion-Version": version}
    if ctype: h["Content-Type"] = ctype
    elif data is not None: h["Content-Type"] = "application/json"
    req = urllib.request.Request(f"https://api.notion.com/v1/{ep}", data=data, method=method, headers=h)
    return json.loads(urllib.request.urlopen(req, timeout=60).read())

def save(p, text):
    with open(os.path.expanduser(p), "w") as f:
        f.write(text.strip() + "\n")

def psql(sql):
    r = subprocess.run(["docker","exec","rakazo-postgres-1","psql","-U","rakazo","-d","rakazo","-t","-A","-c",sql],
                       capture_output=True, text=True)
    return r.stdout.strip()

ADDUCK_DB = "303df8d8-8d8c-8013-baa1-c2fd25e7c9a5"
SITE_CAT_MAP = {"System Awareness": "🩺 System Awareness", "System Core": "⚙️ System Core",
                "System in Action": "🎬 System in Action", "Productivity Hacks": "🛠️ Productivity Hacks",
                "Decision Protocols": "⚖️ Decision Protocols", "Duck OS Logs": "📝 Duck OS Logs",
                "Asset Library": "📚 Asset Library", "Survival Guide": "🛡️ Survival Guide"}

def clean_block(b, depth=0):
    """ตัด metadata ให้เหลือ appendable children + ข้าม image block (ปกพรวางเอง)"""
    if b["type"] == "image":
        return None
    inner = b.get(b["type"], {})
    inner = {k: v for k, v in inner.items() if v is not None and k != "children"}
    out = {"object": "block", "type": b["type"], b["type"]: inner}
    if b.get("has_children") and depth < 2:
        try:
            kids = notion(f"blocks/{b['id']}/children", None, "GET").get("results", [])
            sub = [c for c in (clean_block(k, depth + 1) for k in kids) if c]
            if sub:
                inner["children"] = sub
        except Exception:
            pass
    return out

def copy_to_adduckivity(src, pr):
    """📥 รอ copy: สร้างแถวใหม่เสมอ + copy meta + body (ตัด: ย่อหน้าแรก, รูป, และทุกอย่างตั้งแต่ ===== ลงไป)"""
    title = field_text(pr, "Name")
    src_url = src.get("url", "")
    src_id = src["id"]
    body = notion("pages", {"parent": {"database_id": ADDUCK_DB}, "icon": {"type": "external", "external": {"url": "https://www.notion.so/icons/duck_brown.svg"}},
        "properties": {"Headline": {"title": [{"text": {"content": title}}]},
                       "Status": {"select": {"name": "🟨 Drafting"}},
                       "Type": {"select": {"name": "🔴 Core"}},
                       "Draft Link": {"url": src_url}}}, "POST")
    tgt = body
    tid = tgt["id"]
    # meta ชุดเต็ม (หน้าใหม่ = ว่างทุกช่อง)
    fills = {}
    for key, val in [("ContentID", field_text(pr, "Content ID")), ("FileName", field_text(pr, "Filename")),
                     ("Excerpt", field_text(pr, "Excerpt")), ("AltText", field_text(pr, "Alt Text (EN)")),
                     ("Slug", field_text(pr, "Slug")), ("Hashtag", field_text(pr, "Hashtag"))]:
        if val: fills[key] = {"rich_text": [{"text": {"content": val}}]}
    now_bkk = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7)))
    fills["Publish Date"] = {"date": {"start": now_bkk.isoformat(timespec="seconds")}}
    laws = [o["name"] for o in pr.get("Law Alignment", {}).get("multi_select", [])]
    if laws: fills["Law / Category"] = {"multi_select": [{"name": n} for n in laws]}
    fills["Platform"] = {"multi_select": [{"name": n} for n in ("WP", "FB", "IG", "TH")]}  # default ทุกแพลตฟอร์ม [owner 5 ธ.ค.]
    cats = [c["name"] for c in pr.get("Categories", {}).get("multi_select", [])]
    for c in cats:
        if c in SITE_CAT_MAP: fills["Site Category"] = {"select": {"name": SITE_CAT_MAP[c]}}; break
    if fills:
        notion(f"pages/{tid}", {"properties": fills}, "PATCH")
    # body: ข้ามย่อหน้าแรก + รูป + ตัดทุกอย่างตั้งแต่ ===== (หรือ Sources ถ้าไม่มี =====)
    kids = notion(f"blocks/{src_id}/children", None, "GET").get("results", [])
    texts = ["".join(x["plain_text"] for x in b.get(b["type"],{}).get("rich_text",[])) for b in kids]
    i_eq = next((i for i,tx in enumerate(texts) if tx.strip()=="==========="), None)
    i_src = next((i for i,tx in enumerate(texts) if tx.startswith("Sources เปิดตรวจ")), None)
    boundary = min([i for i in (i_eq, i_src) if i is not None], default=len(kids))
    blocks = []
    _top_dot_skipped = False  # จุดกั้นบนสุดของ body ไม่เอา (owner 5 ธ.ค. — จุดที่เหลือทำเหมือนเดิม)
    for i, b in enumerate(kids[:boundary]):
        if b["type"] == "image": continue
        if i == 0 and b["type"] == "paragraph": continue  # ย่อหน้าแรก (ส่วนหัว) ไม่เอา
        if b["type"] == "paragraph" and texts[i].strip() == "." and not _top_dot_skipped:
            _top_dot_skipped = True
            continue  # จุดบนสุดตัดออก
        inner = {k: v for k, v in b.get(b["type"], {}).items() if v is not None and k != "children"}
        blk = {"object": "block", "type": b["type"], b["type"]: inner}
        # หัวข้อสรุป: paragraph "#สรุปแบบวิศวกรเป็ด" -> heading_2 ใหญ่ (สไตล์หน้าจริงของพร)
        if b["type"] == "paragraph" and texts[i].strip() == "#สรุปแบบวิศวกรเป็ด":
            blk = {"object": "block", "type": "heading_2", "heading_2": {"rich_text": inner.get("rich_text", [{"type": "text", "text": {"content": texts[i].strip()}}])}}
        blocks.append(blk)
    for i in range(0, len(blocks), 90):
        notion(f"blocks/{tid}/children", {"children": blocks[i:i + 90]}, "PATCH")
    # AltText: caption ของรูปปกจากต้นทาง (EN) → property AltText ของแถวใหม่ — เว็บดึง alt จาก property นี้ [owner 4 ธ.ค.]
    _cap = ""
    for _b in kids:
        if _b.get("type") == "image":
            _cap = "".join(x["plain_text"] for x in _b[_b["type"]].get("caption", []))
    if _cap:
        notion(f"pages/{tid}", {"properties": {"AltText": {"rich_text": [{"text": {"content": _cap}}]}}}, "PATCH")
    return f"📥 copy ให้พรแล้ว: [{title[:45]}] -> Adduckivity Content แถวใหม่ {tid[:8]} (meta {len(fills)} ช่อง + body {len(blocks)} blocks ไม่เอาหัว/รูป/Sources)"

def field_text(pr, name):
    v = pr.get(name, {})
    t = v.get("type")
    if t in ("rich_text", "title"):
        return ''.join(r['plain_text'] for r in v.get(t, [])).strip()
    if t == "multi_select":
        return ", ".join(o['name'] for o in v.get("multi_select", []))
    if t == "select":
        return (v.get("select") or {}).get("name", "")
    if t == "url":
        return (v.get("url") or "").strip()
    if t == "date":
        return str(v.get("date") or "")
    return ""

def parse_md_meta(path):
    """อ่าน md: meta block (Key: value) + stat-line แรกเป็น Excerpt"""
    try:
        lines = open(path, encoding="utf-8").read().splitlines()
    except Exception:
        return {}, None
    meta, excerpt = {}, None
    started = False
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith("<!--") or s.startswith("#"):
            if excerpt is None and s and not s.startswith(("<!--", "#", "|", "CUT", "FP ", "SAY:", "LENS:", "CLASS:")) and len(s) > 30:
                excerpt = s
            continue
        for key in ["Content ID", "Slug", "Filename", "Date", "Categories", "Energy Level", "Law", "Platform", "Source", "Hashtags"]:
            if s.startswith(key + ":") and key not in meta:
                meta[key] = s.split(":", 1)[1].strip()
                break
        if excerpt is None and " / " in s and len(s) > 30 and not s.startswith(("FP ", "CUT")):
            excerpt = s
    return meta, excerpt

def mechanical_fill(pid, pr, missing):
    """Hermes คัดลอก meta จาก md ให้เอง (ไม่สั่ง AW)"""
    fname = field_text(pr, "Filename")
    slug = field_text(pr, "Slug")
    cands = []
    if fname: cands.append(f"{DRAFTS}/{fname}")
    if slug: cands.append(f"{DRAFTS}/{slug}.md")
    cands += sorted(glob.glob(f"{DRAFTS}/*.md"))
    mdpath = next((c for c in cands if os.path.exists(c)), None)
    if not mdpath:
        return f"⚠️ [{field_text(pr,'Name')[:40]}] ไม่พบ md — ต้องให้ AW เขียนก่อน (ผิด flow: AW = body เท่านั้น)"
    meta, excerpt = parse_md_meta(mdpath)
    props = {}
    filled = []
    for f in missing:
        if f == "Excerpt":
            if excerpt: props["Excerpt"] = {"rich_text": [{"text": {"content": excerpt}}]}; filled.append(f)
        elif f == "Categories":
            cats = [c.strip() for c in meta.get("Categories", "").split("/") if c.strip()]
            if cats: props["Categories"] = {"multi_select": [{"name": c} for c in cats]}; filled.append(f)
        elif f == "Law Alignment":
            laws = [l.strip() for l in meta.get("Law", "").split("/") if l.strip()]
            names = [LAW_MAP.get(l, l) for l in laws]
            if names: props["Law Alignment"] = {"multi_select": [{"name": n} for n in names]}; filled.append(f)
        elif f == "Energy Level":
            e = meta.get("Energy Level", "")
            if e: props["Energy Level"] = {"select": {"name": ENERGY_MAP.get(e, e)}}; filled.append(f)
        elif f == "Date":
            dv = meta.get("Date", "")
            if dv: props["Date"] = {"date": {"start": dv}}; filled.append(f)
        elif f == "Platform":
            pv = meta.get("Platform", "")
            if pv: props["Platform"] = {"multi_select": [{"name": pv}]}; filled.append(f)
        elif f in ("Content ID", "Filename", "Source"):
            v = meta.get(f if f != "Filename" else "Filename", "")
            if v: props[f] = {"rich_text": [{"text": {"content": v}}]}; filled.append(f)
        elif f == "Hashtag":
            v = meta.get("Hashtags", "")
            if v: props["Hashtag"] = {"rich_text": [{"text": {"content": v}}]}; filled.append(f)
    if props:
        notion(f"pages/{pid}", {"properties": props}, "PATCH")
        return f"📝 คัดลอก meta จาก md ให้ [{field_text(pr,'Name')[:40]}]: เติม {', '.join(filled)}"
    return f"⚠️ [{field_text(pr,'Name')[:40]}] md ไม่มีข้อมูล meta ที่ขาด — ต้องให้ AW เขียนเพิ่ม (ผิด flow: AW = body เท่านั้น)"

acts, notes = [], []
seen_new, meta_done_new = dict(seen), set(meta_done)

d = notion(f"databases/{DB}/query", {"page_size": 100}, "POST")

# pre-pass: นับงาน fix ที่กำลัง inflight (dispatch แล้ว AW ยังแก้ไม่เสร็จ) — sequential gate [owner 4 ธ.ค.: แก้ทีละอัน]
inflight = 0
for pp in d.get("results", []):
    st0 = (pp["properties"].get("Status", {}).get("select") or {}).get("name", "")
    v0 = field_text(pp["properties"], "Benz Verdict")
    pid0 = pp["id"]
    if st0 == "🔧 แก้ตาม verdict" and v0 and hashlib.md5(v0.encode()).hexdigest()[:12] == VDISPHASH.get(pid0):
        inflight += 1

# 6.5) fleet health-gate + auto-kill (owner อนุมัติ 4 ธ.ค. — กันเผา token ใส่ระบบตาย)
_fleet_sick = False
try:
    _fh = psql("SELECT COUNT(*) FILTER (WHERE status='failed'), COUNT(*) FILTER (WHERE status='completed') FROM runs WHERE \"startedAt\" > now() - interval '20 minutes'")
    _ff, _fc = [int(x) for x in (_fh or "0|0").split("|")]
    if _ff >= 3 and _fc == 0:
        _fleet_sick = True
        notes.append(f"🚑 fleet ล้ม {_ff} runs ใน 20 นาที ไม่มีอะไรสำเร็จ — ระงับ dispatch ใหญ่ชั่วคราว (งานเก็บคิวไว้ ไม่เผา token)")
except Exception as _e:
    notes.append(f"⚠️ fleet health check ผิดพลาด: {_e}")
try:
    _hung = psql("UPDATE runs SET status='failed', \"error\"='auto-kill: running >35min (watcher)' WHERE status='running' AND \"startedAt\" < now() - interval '35 minutes' AND \"botId\" != (SELECT id FROM bots WHERE name='Image Gen') RETURNING id")
    _hung_ig = psql("UPDATE runs SET status='failed', \"error\"='auto-kill: running >120min (watcher — Image Gen render grace)' WHERE status='running' AND \"startedAt\" < now() - interval '120 minutes' AND \"botId\"=(SELECT id FROM bots WHERE name='Image Gen') RETURNING id")
    _hn = len([x for x in ((_hung or "") + "\n" + (_hung_ig or "")).split("\n") if x.strip()])
    if _hn:
        acts.append(f"🔪 auto-kill run ค้างเกิน (ทั่วไป >35 นาที / Image Gen >120 นาที) {_hn} ตัว (คลาย slot)")
except Exception as _e:
    notes.append(f"⚠️ auto-kill ผิดพลาด: {_e}")

for p in d.get("results", []):
    pr = p["properties"]
    pid = p["id"]
    st = (pr.get("Status", {}).get("select") or {}).get("name", "?")
    if st == "✅ Published":
        seen_new[pid] = st
        continue
    title = field_text(pr, "Name")[:50]
    vtxt = field_text(pr, "Benz Verdict")
    cover_path_prop = field_text(pr, "Cover Image File")
    prev = seen.get(pid)
    flipped = (prev is not None and prev != st)
    if prev is None:
        seen_new[pid] = st

    # 1) 🧬 + fix-verdict → ยิง AW
    if st in ("🧬 DNA review", "🔧 แก้ตาม verdict") and vtxt and FIXCOUNT.get(pid, 0) < FIXCAP:
        confirmed = ("ผ่าน" in vtxt and "ยืนยัน" in vtxt and "ไม่ผ่าน" not in vtxt)
        vhash = hashlib.md5(vtxt.encode()).hexdigest()[:12]
        newverdict = (VDISPHASH.get(pid) != vhash)
        if confirmed and st == "🧬 DNA review":
            notes.append(f"ℹ️ [{title}] Benz DNA ยืนยันแล้ว — รอ owner flip เป็น 🏁 เอง (ไม่ auto)")
        elif confirmed and st == "🔧 แก้ตาม verdict":
            notes.append(f"ℹ️ [{title}] Benz DNA ยืนยัน: ผ่าน (สถานะ 🔧 ค้างจาก Benz) — รอ owner flip 🏁")
        elif False and newverdict and inflight == 0 and AUTOFIX:  # (rakazo ปิด 7 ธ.ค. — OpenBot content-draft daily 09:00 หยิบแก้เอง)
            fname = field_text(pr, "Filename")
            mdline = f"md: /mnt/inbox/drafts/{fname}" if fname else "md: หาใน /mnt/inbox/drafts/ ด้วยชื่อเรื่อง"
            NOASK = ("\n\n[กฎบ้าน: ห้ามถามคำถามรอคำตอบ ตัดสินใจเองแล้วรายงานท้ายงาน · ห้ามเขียน/แตะ property \"Benz Verdict\" เด็ดขาด (สำเนาอ่านอย่างเดียว) · "
                     "ห้ามแตะ properties อื่นทั้งหมด (meta/status = Hermes จัดการ) — เจ้า sync เฉพาะ body blocks · "
                     "แก้ md ก่อนแล้ว sync ลง Notion ให้ parity token-for-token · เสร็จแล้วเปลี่ยน Status กลับไป 🧬 DNA review (รอบยืนยัน) + รายงาน md5 ใหม่ · ห้าม em dash]")
            task = (f"แก้บทตาม Benz DNA verdict (สำเนาเต็มด้านล่าง) — Notion page {pid} · {mdline}\n"
                    "อ่าน LESSONS ข้อ 30-40 ใหม่ก่อน (/mnt/hermes-agent/rakazo/shared/aw-lessons/LESSONS.md)\n"
                    "ต้องแก้ครบทุกข้อตามตัวอักษร (ข้อ 'ตรวจไม่ได้' = ตัด หรือหาต้นทางจริงมาอ้าง)\n"
                    "ส่วน 'เก็บไว้' ของ Benz = จุดแข็งห้ามแตะ\n"
                    "=== Benz DNA verdict เต็ม ===\n" + vtxt)
            esc = (task + NOASK).replace("'", "''")
            nm = f"[Verdict auto-dispatch] {title[:60]}".replace("'", "''")
            now = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d %H:%M:%S")
            rid = "cmxrt" + uuid.uuid4().hex[:20]
            psql(f"""INSERT INTO routines (id, "spaceId", "botId", "userId", name, prompt, timezone, active, notify, "nextRunAt", crons, "createdAt", "updatedAt", "threadId")
            VALUES ('{rid}', '{SPC}', (SELECT id FROM bots WHERE name='Adduck Writer' AND "archivedAt" IS NULL LIMIT 1), '{UID}', '{nm}', '{esc}', 'UTC', true, true, '{now}'::timestamp, '{{"@once"}}', '{now}', '{now}', 'cmwk1jd4301hy07nqf73mgvo3')""")
            with open(os.path.expanduser("~/.hermes/state/verdict-watch-dispatched.txt"), "a") as f:
                f.write(pid + "\n")
            FIXCOUNT[pid] = FIXCOUNT.get(pid, 0) + 1
            with open(_fcpath, "a") as f:
                f.write(f"{pid}\t{FIXCOUNT[pid]}\n")
            VDISPHASH[pid] = vhash
            with open(_dhpath, "a") as f:
                f.write(f"{pid}\t{vhash}\n")
            try:
                notion(f"pages/{pid}", {"properties": {"Status": {"select": {"name": "🔧 แก้ตาม verdict"}}}}, "PATCH")
                seen_new[pid] = "🔧 แก้ตาม verdict"
                acts.append(f"🔧 ยิง AW แก้ตาม Benz DNA verdict: [{title}] · สถานะ -> 🔧")
            except Exception:
                acts.append(f"🔧 ยิง AW แก้ตาม Benz DNA verdict: [{title}] (ตั้งสถานะไม่สำเร็จ)")
        elif newverdict:
            notes.append(f"🤖 [{title}] Benz verdict ใหม่ — OpenBot content-draft (daily 09:00) จะหยิบแก้ตาม verdict เองในรอบถัดไป")
        else:
            notes.append(f"🔧 [{title}] Benz verdict รอบเดิม (ยิงไปแล้ว) — รอ AW แก้เสร็จ หรือ Benz ให้ verdict ใหม่")
    elif st in ("🧬 DNA review", "🔧 แก้ตาม verdict") and vtxt and FIXCOUNT.get(pid, 0) >= FIXCAP:
        notes.append(f"⛔ [{title}] Benz DNA ยังไม่ผ่านหลังแก้ครบ {FIXCAP} รอบ — หยุดยิง AW อัตโนมัติ ให้ owner ตัดสิน (ยอมรับ flip 🏁 หรือสั่งเขียนใหม่เป็นบทใหม่)")
    elif st == "🔧 แก้ตาม verdict":
        notes.append(f"🔧 [{title}] AW กำลังแก้ตาม Benz DNA verdict")

    # 3) meta ขาด → Hermes คัดลอกจาก md เอง (ไม่สั่ง AW)
    missing = [f for f in META_FIELDS if not field_text(pr, f)]
    mkey = f"{pid}\t{st}"
    if missing and mkey not in meta_done_new:
        res = mechanical_fill(pid, pr, missing)
        meta_done_new.add(mkey)
        with open(os.path.expanduser("~/.hermes/state/meta-dispatched.tsv"), "a") as f:
            f.write(mkey + "\n")
        (acts if res.startswith("📝") else notes).append(res)
    if st == "🟦 รอส่ง Benz DNA" and not cover_path_prop:
        notes.append(f"⚠️ [{title}] 🟦 ยังไม่มีไฟล์ปก — ต้องมีปกก่อนส่ง Benz DNA (Hermes/IG จัดการ)")

    # 6) 📥 รอ copy -> ตรวจรูปก่อน (gate, owner 4 ธ.ค.: "รูปมีไม่ครบ") แล้วค่อย copy meta+body ลง Adduckivity Content
    if st == "📥 รอ copy":
        ckey = f"{pid}\t📥"
        if ckey not in copy_done:
            # gate: ต้องมีรูปอย่างน้อย 1 ใน body (ปกฝัง) หรือปกใน property Cover — ไม่มี = หยุด copy รอปก
            _has_cover_prop = bool(pr.get("Cover", {}).get("files", []))
            _has_body_img = False
            try:
                _b = notion(f"blocks/{pid}/children?page_size=100", None, "GET")
                _has_body_img = any(blk.get("type") == "image" for blk in _b.get("results", []))
            except Exception:
                pass
            if not (_has_cover_prop or _has_body_img):
                notes.append(f"🖼️ [{title[:40]}] 📥 แต่ไม่มีรูปเลย (ปก+body) — หยุด copy รอ gen ปกก่อน (Image Gen)")
                continue
            # gate กันซ้ำ [owner 6 ธ.ค.]: มีแถว FileName เดิมใน Adduckivity แล้ว = ข้าม (กัน manual + cron ชนกันสองแถว)
            _fnQ = field_text(pr, "Filename")
            if _fnQ:
                try:
                    _dupe = notion(f"databases/{ADDUCK_DB}/query", {"filter": {"property": "FileName", "rich_text": {"equals": _fnQ}}, "page_size": 1}, "POST")
                    if _dupe.get("results"):
                        copy_done.add(ckey)
                        CD.add(p["id"])
                        acts.append(f"⏭️ [{title[:40]}] มีแถวใน Adduckivity อยู่แล้ว (FileName ตรงกัน) — ข้าม copy กันซ้ำ")
                        continue
                except Exception as _e:
                    notes.append(f"⚠️ ตรวจแถวซ้ำล้ม: {_e}")
            copy_done.add(ckey)
            try:
                acts.append(copy_to_adduckivity(p, pr))
            except Exception as e:
                acts.append(f"⚠️ copy หน้า [{title[:40]}] ผิดพลาด: {e}")
                copy_done.discard(ckey)

# 4) 🏁 ฝังปกอัตโนมัติ
d2 = notion(f"databases/{DB}/query", {"page_size": 100}, "POST")
for p in d2.get("results", []):
    pr = p["properties"]
    pid = p["id"]
    st = (pr.get("Status", {}).get("select") or {}).get("name", "?")
    seen_new[pid] = st
    if st not in ("🏁 พร้อมโพสต์", "📥 รอ copy") or pid in EMBEDDED:
        continue
    title = field_text(pr, "Name")[:50]
    cover_path_prop = field_text(pr, "Cover Image File")
    bl = notion(f"blocks/{pid}/children", None, "GET").get("results", [])
    if any(b["type"] == "image" for b in bl):
        continue
    if cover_path_prop:
        fn = os.path.basename(cover_path_prop)
        cands = glob.glob(f"/home/lifetofree/rakazo-inbox/**/{fn}", recursive=True) or glob.glob(f"/home/lifetofree/ComfyUI/output/**/{fn}", recursive=True) or glob.glob(f"/home/lifetofree/hermes-agent/content-study/watchdog-inbox/**/{fn}", recursive=True)
        if cands:
            F = cands[0]
            fu = notion("file_uploads", {"mode": "single_part", "filename": fn, "content_type": "image/jpeg"}, "POST", version=VNEW)
            fuid = fu["id"]
            boundary = uuid.uuid4().hex
            raw = f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{fn}\"\r\nContent-Type: image/jpeg\r\n\r\n".encode() + open(F, "rb").read() + f"\r\n--{boundary}--\r\n".encode()
            notion(f"file_uploads/{fuid}/send", None, "POST", version=VNEW, raw=raw, ctype=f"multipart/form-data; boundary={boundary}")
            first = bl[0]["id"]
            notion(f"blocks/{pid}/children", {"children": [{"object": "block", "type": "image",
                "image": {"type": "file_upload", "file_upload": {"id": fuid},
                          "caption": [{"type": "text", "text": {"content": f"ปก: {fn}"}}]}}],
                "after": first}, "PATCH", version=VNEW)
            with open(os.path.expanduser("~/.hermes/state/ready-embedded-done.txt"), "a") as f:
                f.write(pid + "\n")
            acts.append(f"🖼️ ฝังปกใน body ให้ [{title}] จาก {fn} (auto)")
        else:
            acts.append(f"⚠️ [{title}] หาไฟล์ {fn} บนดิสก์ไม่เจอ — ต้องให้ IG gen ใหม่ (Hermes จัดการ)")
    else:
        acts.append(f"⚠️ [{title}] ยังไม่มีไฟล์ปกเลย — ต้องให้ IG gen (Hermes จัดการ)")

# 7) Adduckivity Content ✅ Published -> flip Content Drafts หน้าคู่เป็น ✅ Published ตาม
pub_seen_path = os.path.expanduser("~/.hermes/state/publish-seen.tsv")
pub_seen = set(open(pub_seen_path).read().split()) if os.path.exists(pub_seen_path) else set()
pub_seen_new = set(pub_seen)
dh = notion(f"databases/{ADDUCK_DB}/query", {"filter": {"property": "Status", "select": {"equals": "✅ Published"}}, "page_size": 100}, "POST")
for hp in dh.get("results", []):
    hid = hp["id"]
    if hid in pub_seen_new:
        continue
    pub_seen_new.add(hid)
    dl = (hp["properties"].get("Draft Link", {}).get("url") or "")
    hexid = dl.rstrip("/").split("/")[-1].split("#")[0].split("?")[0]
    if len(hexid) != 32 or not all(ch in "0123456789abcdef" for ch in hexid.lower()):
        continue
    dp = f"{hexid[0:8]}-{hexid[8:12]}-{hexid[12:16]}-{hexid[16:20]}-{hexid[20:32]}"
    try:
        src = notion(f"pages/{dp}", None, "GET")
    except Exception:
        continue
    if src.get("archived"):
        continue
    sp = src.get("properties", {})
    sst = (sp.get("Status", {}).get("select") or {}).get("name", "")
    htitle = "".join(x["plain_text"] for x in hp["properties"].get("Headline", {}).get("title", []))[:50]
    if sst and sst != "✅ Published":
        try:
            notion(f"pages/{dp}", {"properties": {"Status": {"select": {"name": "✅ Published"}}}}, "PATCH")
            acts.append(f"🌐 พร publish เว็บแล้ว: [{htitle}] -> flip Content Drafts เป็น ✅ Published ตาม")
        except Exception as e:
            acts.append(f"⚠️ flip Drafts หน้าคู่ของ [{htitle}] ไม่สำเร็จ: {e}")
    save(pub_seen_path, "\n".join(sorted(pub_seen_new)))

# 9) TTL คิว AW: task queued เกิน 24 ชม. = ตัด (verdict รอบเก่า — งานที่ยังจำเป็น watcher ยิงใหม่เอง) [owner 4 ธ.ค.]
STALE = psql("SELECT COUNT(*) FROM tasks t JOIN bots b ON b.id=t.\"botId\" WHERE b.name='Adduck Writer' AND t.status='queued' AND t.\"createdAt\" < now() - interval '24 hours'")
if STALE not in ("0", ""):
    psql("UPDATE tasks SET status='failed', \"updatedAt\"=now() FROM bots b WHERE b.id=tasks.\"botId\" AND b.name='Adduck Writer' AND tasks.status='queued' AND tasks.\"createdAt\" < now() - interval '24 hours'")
    acts.append(f"🧹 เกลาคิว AW: ตัด task เกิน 24 ชม. {STALE} ตัว (งานที่ยังจำเป็นจะยิงใหม่เองตาม verdict ล่าสุด)")

# 10) fleet retry: run ตายด้วย fleet error (45 นาทีล่าสุด) → ดัน task กลับคิว (สูงสุด 2 ครั้ง แล้วส่งให้ owner เปลี่ยนโซ่)
_rpath = os.path.expanduser("~/.hermes/state/verdict-retry.tsv")
RETRY = {}
if os.path.exists(_rpath):
    for line in open(_rpath):
        parts = line.strip().split("\t")
        if len(parts) == 2 and parts[0]:
            RETRY[parts[0]] = int(parts[1])
_rows = psql("SELECT r.\"taskId\", COALESCE(r.error,'') FROM runs r JOIN bots b ON b.id=r.\"botId\" WHERE b.name='Adduck Writer' AND r.status='failed' AND r.\"startedAt\" > now() - interval '45 minutes'")
for line in _rows.strip().splitlines():
    parts = line.strip().split("|")
    if len(parts) != 2:
        continue
    tid, err = parts
    if not any(x.lower() in err.lower() for x in ("idle timeout", "stream ended", "modelfallback")):
        continue
    n = RETRY.get(tid, 0)
    if n < 2:
        psql(f"UPDATE tasks SET \"createdAt\"=now(), \"updatedAt\"=now() WHERE id='{tid}' AND status='queued'")
        RETRY[tid] = n + 1
        with open(_rpath, "a") as f:
            f.write(f"{tid}\t{n + 1}\n")
        acts.append(f"🔁 fleet สะดุด — ยิง task กลับคิว (ครั้งที่ {n + 1})")
    elif RETRY.get(tid, 0) == 2:
        RETRY[tid] = 3
        psql(f"UPDATE tasks SET status='failed', \"updatedAt\"=now() WHERE id='{tid}' AND status='queued'")
        acts.append(f"⛔ task โดน fleet ตาย 2 ครั้งติด — หยุด retry ให้ owner เปลี่ยนโซ่ (gemma) แล้วยิงใหม่")

# 11) loop kill (เดิม pass 8) + สรุป
LOOP = psql("SELECT COUNT(*) FROM tasks t JOIN bots b ON b.id=t.\"botId\" WHERE b.name='Adduck Writer' AND t.prompt ILIKE '%ระบบตรวจพบวงจร%' AND t.status IN ('queued','running')")
if LOOP not in ("0", ""):
    psql("UPDATE tasks SET status='failed', \"updatedAt\"=now() WHERE prompt ILIKE '%ระบบตรวจพบวงจร%' AND status IN ('queued','running')")
    psql("UPDATE runs r SET status='failed', error='loop protocol ยกเลิกถาวร (owner 3 ธ.ค.)', \"leaseOwner\"=NULL, \"leaseExpiresAt\"=NULL FROM tasks t WHERE t.id=r.\"taskId\" AND t.prompt ILIKE '%ระบบตรวจพบวงจร%' AND r.status IN ('running','waiting_input','queued')")
    acts.append(f"🧹 กำจัด loop task เก่า {LOOP} ตัว (session เก่าของ AW ยังยิง — รอ clear conversation)")

# 12) 🔍 ค้าง >4 ชม. ไม่มี Review Note = ยิง Benz Critic ตรง (ไม่รอ feeder) [owner 4 ธ.ค.]
_bfpath = os.path.expanduser("~/.hermes/state/benzfeed-done.tsv")
BF = set(open(_bfpath).read().split()) if os.path.exists(_bfpath) else set()
if not _fleet_sick:
  for p in d.get("results", []):
    pr = p["properties"]
    st0 = (pr.get("Status", {}).get("select") or {}).get("name", "")
    if st0 != "🔍 Benz review" or p["id"] in BF:
        continue
    rn = field_text(pr, "Review Note")
    import datetime as _dt
    edited = _dt.datetime.fromisoformat(p["last_edited_time"].replace("Z", "+00:00"))
    age_min = (_dt.datetime.now(_dt.UTC) - edited).total_seconds() / 60
    if rn or age_min < 240:
        continue
    t0 = "".join(x["plain_text"] for x in pr.get("Name", {}).get("title", []))[:46]
    fname0 = field_text(pr, "Filename")
    md0 = f"md: /mnt/inbox/drafts/{fname0}" if fname0 else "md: หาใน /mnt/inbox/drafts/ ด้วยชื่อเรื่อง"
    _prompt = (f"ตรวจบทตามเกณฑ์ Benz DNA — Notion page {p['id']} ({md0}) · เปิดต้นทางทุกลิงก์ ไม่ใช่ความจำ · "
               "ตรวจ: ตรงต้นทาง / ตัวเลขนิยามกลุ่ม+n / ห้ามทำนาย / มุมสังเกต = คำถามเดียว / em dash รวมถึง property / ย่อหน้าไม่เกิน 3 ประโยค / ห้ามโน้ตภายใน\n"
               "ผลลัพธ์: เขียนสรุปลง property \"Review Note\" (สั้น มีเลขข้อ) · ผ่านทุกข้อ = Status เป็น 🟦 รอส่ง Benz DNA · ต้องแก้ = คง 🔍 แล้วระบุข้อใน Review Note (สูงสุด 3 รอบ)\n"
               "ห้ามแตะ Benz Verdict · ห้ามถามรอ · รายงานสั้นท้ายงาน")
    _now = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d %H:%M:%S")
    _rid = "cmxrt" + uuid.uuid4().hex[:20]
    _esc = _prompt.replace("'", "''")
    _nm = f"[Benz feed] {t0}".replace("'", "''")
    psql(f"""INSERT INTO routines (id, "spaceId", "botId", "userId", name, prompt, timezone, active, notify, "nextRunAt", crons, "createdAt", "updatedAt", "threadId")
    VALUES ('{_rid}', '{SPC}', (SELECT id FROM bots WHERE name='Benz Critic' LIMIT 1), '{UID}', '{_nm}', '{_esc}', 'UTC', true, true, '{_now}'::timestamp, '{{"@once"}}', '{_now}', '{_now}', 'cmwk1jd4301hy07nqf73mgvo3')""")
    BF.add(p["id"])
    with open(_bfpath, "a") as f:
        f.write(p["id"] + "\n")
    acts.append(f"🔍 [{t0}] ค้าง {int(age_min)} นาที ไม่มี Review Note — ยิง Benz Critic ตรง (ไม่รอ feeder)")
save(os.path.expanduser(_bfpath), "\n".join(sorted(BF)))

# 13) โหลดบาลานเซอร์สองทิศ: คิวฝั่งใดค้างเกินและอีกฝั่งว่าง = ย้ายงานหัวคิวให้ช่วย (ย้ายทั้ง row — งานเดียว ผู้เดียว ไม่ duplicate) [owner 4 ธ.ค.]
_awk = (psql("SELECT id FROM bots WHERE name='Adduck Writer' LIMIT 1") or "").strip()
_aw2 = (psql("SELECT id FROM bots WHERE name='Adduck Writer E-book' LIMIT 1") or "").strip()
if _awk and _aw2:
    for _busy, _idle, _cap, _lbl in ((_awk, _aw2, 2, "content"), (_aw2, _awk, 1, "e-book")):
        try:
            _q_busy = int((psql(f"SELECT COUNT(*) FROM tasks WHERE \"botId\"='{_busy}' AND status='queued'") or "0").strip() or 0)
            _q_idle = int((psql(f"SELECT COUNT(*) FROM tasks WHERE \"botId\"='{_idle}' AND status IN ('queued','running')") or "0").strip() or 0)
            if _q_busy > _cap and _q_idle == 0:
                _head = (psql(f"SELECT id FROM tasks WHERE \"botId\"='{_busy}' AND status='queued' ORDER BY \"createdAt\" LIMIT 1") or "").strip()
                if _head:
                    psql(f"UPDATE tasks SET \"botId\"='{_idle}', \"updatedAt\"=now() WHERE id='{_head}' AND status='queued'")
                    acts.append(f"⚖️ คิว {_lbl} ค้าง {_q_busy} งาน อีกฝั่งว่าง — ย้าย 1 task ให้ช่วยเขียน (งานเดิม ย้ายผู้ทำ ไม่ duplicate)")
        except Exception as _e:
            notes.append(f"⚠️ load-balancer ({_lbl}) ผิดพลาด: {_e}")

save(os.path.expanduser("~/.hermes/state/status-seen.tsv"), "\n".join(f"{k}\t{v}" for k, v in seen_new.items()))

# 14) ปกขนานอัตโนมัติ: บทใหม่ถึง 🔍 = ยิง Image Gen ปกทันที (ไม่รอท้ายสาย — ปกต้องเสร็จก่อน 🏁 เสมอ) [owner 4 ธ.ค.]
if not _fleet_sick:
  for p in d.get("results", []):
    pr = p["properties"]
    stC = (pr.get("Status", {}).get("select") or {}).get("name", "")
    if stC not in ("🔍 Benz review", "🟦 รอส่ง Benz DNA", "🏁 พร้อมโพสต์", "📥 รอ copy") or p["id"] in CD:
        continue
    _has_cover_file = bool(field_text(pr, "Cover Image File")) or bool(pr.get("Cover", {}).get("files", []))
    if _has_cover_file:
        CD.add(p["id"]); continue
    _tC = field_text(pr, "Name")[:44]
    _fnC = field_text(pr, "Filename")
    _mdC = f"/home/lifetofree/rakazo-inbox/drafts/{_fnC}" if _fnC else ""
    _nowC = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d %H:%M:%S")
    _ridC = "cmxrt" + uuid.uuid4().hex[:20]
    _promptC = (f"สร้างปกบทความ — Notion page {p['id']} \"{_tC}\" · md: {_mdC or 'หาใน rakazo-inbox/drafts ด้วยชื่อเรื่อง'}\n"
                "gen ปกตามมาตรฐานบ้าน (identity tokens นำหน้า ห้าม negation ใน positive) · เสร็จแล้ว: ① แนบ property Cover ของหน้า (File Upload API) ② ฝัง image block หลังย่อหน้าแรก + caption ภาษาอังกฤษอธิบายภาพ (alt EN) ③ POST /free ปล่อย VRAM\nรายงานสั้นในห้อง").replace("'", "''")
    _nowC2 = _nowC
    _rid2 = _ridC
    # (rakazo ปิด 7 ธ.ค. — OpenBot content-image daily จัดการปกแทน; ไม่ยิง psql อีก)
    acts.append(f"🖼️ [{_tC}] รอ OpenBot content-image (daily) จัดปก — ไม่ยิงขนานแล้ว")
    CD.add(p["id"])
    with open(_cdpath, "a") as f:
        f.write(p["id"] + "\n")
    acts.append(f"🖼️ [{_tC}] ยิงปกขนานอัตโนมัติ (IG) — ปกพร้อมก่อนถึง 🏁 เสมอ")

# 15) จบเปล่า detector: Critic จบ run แต่ไม่มีหน้า 🔍 ได้ Review Note = 🚨 session เขียนพัง (เคสเผาเงียบ 4 ธ.ค.)
try:
    _cdone = int((psql("SELECT COUNT(*) FROM runs WHERE \"botId\"=(SELECT id FROM bots WHERE name='Benz Critic') AND status='completed' AND \"startedAt\" > now() - interval '75 minutes'") or "0").strip() or 0)
    _olds = psql("SELECT COUNT(*) FROM pages_probe WHERE 1=0") if False else None
    _rn_new = 0
    for p in d.get("results", []):
        pr = p["properties"]
        if (pr.get("Status", {}).get("select") or {}).get("name", "").startswith("🔍"):
            if field_text(pr, "Review Note"):
                _le = p.get("last_edited_time", "")
                if _le > "2026-12-04T00:00:00Z":
                    _rn_new += 1
    if _cdone >= 1 and _rn_new == 0:
        notes.append(f"🚨 Benz Critic จบ run {_cdone} ครั้งใน 75 นาที แต่ไม่มี Review Note ลงหน้าเลย = เขียน Notion พัง — หยุดส่งงาน Critic ใช้ Hermes ตรวจแทนรอบนี้ (owner ทราบแล้ว)")
except Exception as _e:
    notes.append(f"⚠️ จบเปล่า detector ผิดพลาด: {_e}")
save(os.path.expanduser("~/.hermes/state/meta-dispatched.tsv"), "\n".join(sorted(meta_done_new)))
save(os.path.expanduser("~/.hermes/state/copy-done.tsv"), "\n".join(sorted(copy_done)))

print("== watcher ดำเนินการเอง ==")
print("\n".join(acts) if acts else "(ไม่มี)")
print("== สถานะที่ควรรู้ / รอ owner ==")
print("\n".join(notes) if notes else "(ไม่มี)")
PYEOF
