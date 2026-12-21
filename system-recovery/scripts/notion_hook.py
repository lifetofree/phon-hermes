#!/usr/bin/env python3
"""Notion webhook receiver — รับ event จาก Notion แล้ว route ให้ flow ที่เกี่ยว (event-driven ครบวงจร)
- รับ POST /notion → log ทุก event → ตื่น pipeline-bridge (GP sweep: WP leg / RT sweep)
- 🆕 CD leg (19 ธ.ค. — owner อนุมัติ "ข้อ 1"): flip สถานะ Content Drafts → ยิง webhook ของ flow ถัดไปทันที
  - เข้าสถานะ "🏁 พร้อมโพสต์" → ยิง content-image webhook (IG เจนปก)
  - เข้าสถานะ "📥 รอ copy"   → ยิง content-copy webhook (สร้างแถว GP + ฝังปกใน CD)
  - กันยิงซ้ำ: state จำสถานะล่าสุดต่อ page (ไฟล์ CD_STATE) — ยิงเฉพาะตอนสถานะ "เปลี่ยนเข้า" เป้าหมาย
    + หน้าที่เจอครั้งแรก (state ไม่รู้จัก) = seed เงียบ กันยิงทวีปหลัง restart
  - bridge ไม่ยิง CD แล้ว (CD_FIRES_ENABLED=False ตามสั่ง 18 ธ.ค.) — CD leg นี้คือผู้ยิงเดียว
- Signature: HMAC-SHA256 (X-Notion-Signature) เทียบ token ใน ~/.hermes/cache/notion-hook-token
  - ถ้ายังไม่มี token ไฟล์ = LEARN mode (รับหมด + บันทึกสถานะ signature ให้เห็น)
  - มี token แล้ว = ENFORCE (signature ผิด = 401 ทิ้ง)
"""
import json, hmac, hashlib, os, subprocess, threading, urllib.request, time
# --- 19 ธ.ค.: webhook secrets อยู่นอก repo (~/.hermes/secrets/phon-hermes-webhooks.json) ---
def _load_webhook_secrets():
    try:
        return json.load(open(os.path.expanduser("~/.hermes/secrets/phon-hermes-webhooks.json"), encoding="utf-8")).get("webhooks", {})
    except Exception:
        return {}
def _fill_webhook_secret(url):
    def _sub(m):
        return "webhooks/" + m.group(1) + "/" + _load_webhook_secrets().get(m.group(1), "__WEBHOOK_SECRET__")
    return re.sub(r"webhooks/([a-f0-9-]{36})/__WEBHOOK_SECRET__", _sub, url)

from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 8890
LOG = "/home/lifetofree/.hermes/cache/notion-hook.log"
TOKEN_FILE = "/home/lifetofree/.hermes/cache/notion-hook-token"
GP_DB = "303df8d8-8d8c-8013-baa1-c2fd25e7c9a5"

# --- CD flip → webhook (แผนที่สถานะ → flow ถัดไป; URL/secret เดียวกับที่ bridge เคยใช้) ---
CD_FIRE_WEBHOOKS = {
    "🏁 พร้อมโพสต์": {
        "url": "https://signal.openbot.run/v1/webhooks/388e64e7-d261-4b7a-9d1e-c2957ad23b2e/__WEBHOOK_SECRET__",
        "flow": "content-image",
    },
    "📥 รอ copy": {
        "url": "https://signal.openbot.run/v1/webhooks/1234d51b-ef50-43a8-9d7d-dac220fe21c9/__WEBHOOK_SECRET__",
        "flow": "content-copy",
    },
    "__draft__": {
        "url": "https://signal.openbot.run/v1/webhooks/f627d42a-519c-417e-91f6-f52544bcf4f6/__WEBHOOK_SECRET__",
        "flow": "content-draft",
    },
}
for _v in CD_FIRE_WEBHOOKS.values():
    _v["url"] = _fill_webhook_secret(_v["url"])
CD_STATE = "/home/lifetofree/.hermes/cache/notion-hook-cd-state.json"
CD_LOCK = threading.Lock()
NOTION_ENV = os.path.expanduser("~/.hermes/.env")


def log(msg):
    with open(LOG, "a") as f:
        f.write(f"[{__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")


def token():
    try:
        return open(TOKEN_FILE).read().strip()
    except Exception:
        return ""


def notion_api_key():
    try:
        for line in open(NOTION_ENV):
            if line.startswith("NOTION_API_KEY="):
                return line.strip().split("=", 1)[1]
    except Exception:
        pass
    return os.environ.get("NOTION_API_KEY", "")


COLLECT_FILE = "/home/lifetofree/hermes-agent/content-study/benz-re/verdicts_raw.json"


def _collect_benz_verdict(page_data, verdict):
    """🆕 19 ธ.ค.: เก็บ Benz Verdict ตัวจริงลงคลัง RE (dedupe ตาม title+verdict — RE จาก Benz DNA ตัวจริงเท่านั้น)"""
    # กติกา owner 19 ธ.ค.: เฉพาะ Benz DNA ตัวจริง — verdict ที่ติดป้าย "AI วิจารณ์ ไม่ใช่เบนซ์เอง" ไม่เข้าคลัง RE
    if ("ไม่ใช่เบนซ์" in verdict[:200]) or ("AI วิจารณ์" in verdict[:200]):
        log(f"benz-collect SKIP (AI วิจารณ์ ไม่ใช่ Benz จริง): {str(page_data.get('id',''))[:8]}")
        return
    title = ""
    for k, v in (page_data.get("properties") or {}).items():
        if v.get("type") == "title":
            title = "".join(x.get("plain_text", "") for x in v.get("title", []))
    try:
        items = json.load(open(COLLECT_FILE))
        if not isinstance(items, list):
            items = items.get("verdicts", [])
    except Exception:
        items = []
    sig = (title[:60] + "|" + verdict[:100])
    for it in items:
        if (str(it.get("title", ""))[:60] + "|" + str(it.get("benz_verdict", ""))[:100]) == sig:
            return  # มีคำตัดสินเดิมอยู่แล้ว
    items.append({"title": title, "benz_verdict": verdict, "review_note": "",
                  "timestamp": page_data.get("last_edited_time", ""),
                  "content_id": page_data.get("id", "")})
    os.makedirs(os.path.dirname(COLLECT_FILE), exist_ok=True)
    json.dump(items, open(COLLECT_FILE, "w"), ensure_ascii=False, indent=1)
    log(f"benz-collect: +1 verdict ({title[:40]}…) total={len(items)}")


def cd_state_load():
    try:
        return json.load(open(CD_STATE))
    except Exception:
        return {}


def cd_state_save(m):
    json.dump(m, open(CD_STATE, "w"))


def gp_flip_handler(page_id, payload_str):
    """ยิง bridge sweep แบบไม่บล็อกการตอบ (รันหลังตอบ 200 แล้ว)"""
    def run():
        try:
            r = subprocess.run(["python3", "/home/lifetofree/.hermes/scripts/pipeline_bridge.py"],
                               capture_output=True, text=True, timeout=280)
            log(f"bridge after flip {page_id[:8]}: exit={r.returncode} {r.stdout.strip()[:120]} {r.stderr.strip()[:120]}")
        except Exception as e:
            log(f"bridge ERR {page_id[:8]}: {e}")
    threading.Thread(target=run, daemon=True).start()


def cd_flip_handler(page_id):
    """CD leg: เช็คสถานะปัจจุบันของหน้า → เปลี่ยนเข้า 🏁/📥 = ยิง webhook ของ flow ถัดไป (1 ครั้ง/transition)"""
    def run():
        key = notion_api_key()
        if not key or not page_id:
            return
        try:
            req = urllib.request.Request(
                f"https://api.notion.com/v1/pages/{page_id}",
                headers={"Authorization": f"Bearer {key}", "Notion-Version": "2022-06-28"})
            d = json.load(urllib.request.urlopen(req, timeout=30))
            sp = (d.get("properties") or {}).get("Status") or {}
            st = (sp.get("select") or {}).get("name") if sp.get("type") == "select" else None
            if st is None:
                return  # ไม่ใช่หน้าที่มีสถานะ (GP/RT ฯลฯ) — ข้าม
            fire = None
            with CD_LOCK:
                m = cd_state_load()
                prev = m.get(page_id)
                if prev == st:
                    return  # สถานะเดิม — ไม่ทำอะไร (กัน Notion ยิง event ซ้ำ)
                m[page_id] = st
                cd_state_save(m)
                if prev is not None and st in CD_FIRE_WEBHOOKS:
                    fire = CD_FIRE_WEBHOOKS[st]
            if not fire:
                if prev is None:
                    log(f"CD seed {page_id[:8]}: status={st} (เจอครั้งแรก — ไม่ยิง)")
                return
            # 🆕 19 ธ.ค. (ต่อยอด 2): ทุก flip ใน ladder (✍️/🔍/🧬/🔧) → ยิง DRAFT webhook ต่อคิวทันที (เดิม 🔍 ไม่มี trigger = Critic ยืนยันรอ schedule)
            draft_w = CD_FIRE_WEBHOOKS.get("__draft__")
            if st in ("🔧 แก้ตาม verdict", "🧬 DNA review") and draft_w:
                fire = draft_w
                log(f"CD {page_id[:8]}: flip {st} → ยิง draft (AW แก้ตาม verdict ทันที)")
            elif st not in CD_FIRE_WEBHOOKS and st != "✅ Published" and draft_w:
                fire = draft_w
                log(f"CD {page_id[:8]}: flip {st} → ยิง draft (ต่อคิว AW/Critic ทันที)")
            # 🆕 19 ธ.ค.: flip 📥 แต่ยังไม่มีปก → ยิง image แทน copy (IG เขียนใบสั่ง+gen รอบเดียว → QC PASS ยิง copy ต่อเอง)
            if st == "📥 รอ copy":
                fn = ""
                for k, v in (d.get("properties") or {}).items():
                    if v.get("type") == "rich_text" and k.lower() == "filename":
                        fn = "".join(x.get("plain_text", "") for x in v.get("rich_text", [])).strip().lower()
                        if fn:
                            break
                if fn:
                    try:
                        chk = subprocess.run(["docker", "exec", "openbot-real-openbot-1", "ls",
                                              f"/data/outbox/covers/{fn}.png"], capture_output=True, timeout=25)
                        has_cover = (chk.returncode == 0)
                    except Exception as e:
                        has_cover = None
                        log(f"CD cover-check ERR {page_id[:8]}: {str(e)[:60]}")
                    if has_cover is False:
                        imgw = CD_FIRE_WEBHOOKS.get("🏁 พร้อมโพสต์")
                        if imgw:
                            fire = imgw
                            log(f"CD {page_id[:8]}: ยังไม่มีปก → ยิง image แทน copy")
            # 🆕 19 ธ.ค.: collector Benz Verdict ตัวจริง → คลัง reverse engineering
            bv = ""
            for k, v in (d.get("properties") or {}).items():
                if v.get("type") == "rich_text" and k.lower() in ("benz verdict", "benzverdict"):
                    bv = "".join(x.get("plain_text", "") for x in v.get("rich_text", [])).strip()
                    if bv:
                        break
            if bv:
                try:
                    _collect_benz_verdict(d, bv)
                except Exception as ce:
                    log(f"benz-collect ERR {page_id[:8]}: {str(ce)[:80]}")
            payload = json.dumps({"contentId": page_id, "status": st,
                                  "source": "notion-hook", "eventId": f"{page_id}:{st}"},
                                 ensure_ascii=False).encode()
            req2 = urllib.request.Request(fire["url"], payload,
                                          {"Content-Type": "application/json"}, method="POST")
            t0 = time.time()
            resp = urllib.request.urlopen(req2, timeout=60)
            log(f"CD fire {st} {page_id[:8]} → {fire['flow']}: HTTP {resp.status} ({time.time()-t0:.1f}s)")
        except Exception as e:
            log(f"CD ERR {page_id[:8]}: {e}")
    threading.Thread(target=run, daemon=True).start()


class H(BaseHTTPRequestHandler):
    def _reply(self, code, body=b"ok"):
        self.send_response(code)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        sig = self.headers.get("X-Notion-Signature", "")
        tok = token()
        mode = "ENFORCE" if tok else "LEARN"
        ok_sig = False
        calc = ""
        if tok and sig:
            calc = hmac.new(tok.encode(), raw, hashlib.sha256).hexdigest()
            ok_sig = hmac.compare_digest(calc, sig.lower().removeprefix("sha256="))
        elif not tok:
            ok_sig = None  # LEARN
        log(f"IN {self.path} | mode={mode} | verdict={'OK' if ok_sig else ('MISS' if ok_sig is None else 'BAD')}")
        # เก็บ body เต็มของ event ที่ผ่าน signature (ไว้ดึง page id ของแถว archived กลับคืน)
        if ok_sig or ok_sig is None:
            with open("/home/lifetofree/.hermes/cache/notion-hook-events.jsonl", "a") as f:
                f.write(raw.decode("utf-8", "ignore") + "\n")

        if mode == "ENFORCE" and not ok_sig:
            return self._reply(401, b"bad signature")

        try:
            d = json.loads(raw.decode("utf-8", "ignore"))
        except Exception:
            return self._reply(200, b"unparseable-logged")

        # Notion verification handshake: ตอบกลับ verification_token ตอน subscribe
        if isinstance(d.get("verification_token"), str) and not tok:
            return self._reply(200, d["verification_token"].encode())

        ev = d.get("type", "?")
        ent = d.get("entity") or {}
        pid = ent.get("id") or (d.get("page_id") or "")
        data = d.get("data") or {}

        # ทุก event เกี่ยวกับ page (GP/RT/CD) → ตื่น bridge ทันที (GP sweep + RT sweep ยังอยู่กับ bridge)
        if ev in ("page.properties_updated", "page.content_updated", "page.updated") and pid:
            gp_flip_handler(pid or "?", raw.decode("utf-8", "ignore"))
            log(f"FIRE bridge (event={ev}) page={pid[:8]}")
            # 🆕 CD leg: flip สถานะ CD → ยิง webhook flow ถัดไปทันที (image/copy)
            cd_flip_handler(pid)
        return self._reply(200)

    def do_GET(self):
        return self._reply(200, b"notion-hook alive")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    log(f"receiver start port={PORT} mode={'ENFORCE' if token() else 'LEARN'} cd_leg=on")
    HTTPServer(("127.0.0.1", PORT), H).serve_forever()
