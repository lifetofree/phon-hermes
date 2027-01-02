#!/usr/bin/env python3
# vision-proxy: แปลง file:///data/outbox/... ใน image_url เป็น base64 data URI
# + ฉีด Authorization จริง แล้ว forward ไป Unsloth Studio (127.0.0.1:8081)
# เหตุผล: OpenBot (pi harness) ส่งรูปเป็น file:// URL ซึ่ง llama-server ดึงเองไม่ได้
# → รูปหลุด → โมเดลเห็นแต่ text → ตอบว่า "อ่านรูปไม่ได้" (เคสจริง 17 ธ.ค. 2026)
import json, base64, os, urllib.request, urllib.error, mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM = "http://127.0.0.1:8081"  # llama-server เราเอง (ctx 240K) — เดิม 8081 studio ที่ spawn -c 32768 จน AW ล้น context
KEY = open(os.path.expanduser("~/.unsloth/studio/auth/hermes_api_key")).read().strip()
PREFIX = "file:///data/outbox/"
HOST_ROOT = "/home/lifetofree/hermes-agent/content-study/watchdog-inbox/"

def inline_images(obj):
    if isinstance(obj, dict):
        iu = obj.get("image_url")
        if isinstance(iu, dict):
            u = iu.get("url", "") or ""
            if u.startswith(PREFIX):
                p = HOST_ROOT + u[len(PREFIX):]
                try:
                    b = open(p, "rb").read()
                    mt = mimetypes.guess_type(p)[0] or "image/png"
                    iu["url"] = "data:" + mt + ";base64," + base64.b64encode(b).decode()
                    print("inlined:", p, len(b)//1024, "KB", flush=True)
                except Exception as e:
                    print("inline FAIL:", p, e, flush=True)
        for v in obj.values():
            inline_images(v)
    elif isinstance(obj, list):
        for v in obj:
            inline_images(v)
    return obj

class Handler(BaseHTTPRequestHandler):
    def _proxy(self):
        length = int(self.headers.get("Content-Length", 0) or 0)
        body = self.rfile.read(length) if length else None
        if body and self.path.startswith("/v1/chat/completions"):
            try:
                body = json.dumps(inline_images(json.loads(body))).encode()
            except Exception as e:
                print("json passthrough:", e, flush=True)
        req = urllib.request.Request(UPSTREAM + self.path, data=body, method=self.command)
        req.add_header("Content-Type", "application/json")
        req.add_header("Authorization", "Bearer " + KEY)
        try:
            r = urllib.request.urlopen(req, timeout=1800)
            status, ct = r.status, r.headers.get("Content-Type", "application/json")
        except urllib.error.HTTPError as e:
            status, ct, r = e.code, e.headers.get("Content-Type", "application/json"), e
        except Exception as e:
            msg = json.dumps({"error": {"message": f"proxy upstream fail: {e}"}}).encode()
            self.send_response(502)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(msg)))
            self.end_headers()
            self.wfile.write(msg)
            return
        self.send_response(status)
        self.send_header("Content-Type", ct)
        self.end_headers()
        try:
            while True:
                chunk = r.read(4096)
                if not chunk:
                    break
                self.wfile.write(chunk)
                self.wfile.flush()
        except Exception:
            pass
    do_GET = do_POST = _proxy
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    print("vision-proxy on 0.0.0.0:8082 → 127.0.0.1:8081 (studio, ctx 240k)", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8082), Handler).serve_forever()
