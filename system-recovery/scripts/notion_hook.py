#!/usr/bin/env python3
"""Notion webhook receiver — รับ event จาก Notion (ทดลอง GP DB ก่อน)
- รับ POST /notion → log ทุก event → ถ้า GP page flip ✅ Published → ยิง pipeline-bridge (WP leg: featured+date+SiteURL)
- Signature: HMAC-SHA256 (X-Notion-Signature) เทียบ token ใน ~/.hermes/cache/notion-hook-token
  - ถ้ายังไม่มี token ไฟล์ = LEARN mode (รับหมด + บันทึกสถานะ signature ให้เห็น)
  - มี token แล้ว = ENFORCE (signature ผิด = 401 ทิ้ง)
"""
import json, hmac, hashlib, os, subprocess, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 8890
LOG = "/home/lifetofree/.hermes/cache/notion-hook.log"
TOKEN_FILE = "/home/lifetofree/.hermes/cache/notion-hook-token"
GP_DB = "303df8d8-8d8c-8013-baa1-c2fd25e7c9a5"


def log(msg):
    with open(LOG, "a") as f:
        f.write(f"[{__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")


def token():
    try:
        return open(TOKEN_FILE).read().strip()
    except Exception:
        return ""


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

        # ทุก event เกี่ยวกับ page (GP/RT/CD) → ตื่น bridge ทันที (bridge = ผู้ route จริง: มี logic ทุก DB + lock กันซ้ำ)
        if ev in ("page.properties_updated", "page.content_updated", "page.updated") and pid:
            gp_flip_handler(pid or "?", raw.decode("utf-8", "ignore"))
            log(f"FIRE bridge (event={ev}) page={pid[:8]}")
        return self._reply(200)

    def do_GET(self):
        return self._reply(200, b"notion-hook alive")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    log(f"receiver start port={PORT} mode={'ENFORCE' if token() else 'LEARN'}")
    HTTPServer(("127.0.0.1", PORT), H).serve_forever()
