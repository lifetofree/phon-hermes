#!/usr/bin/env python3
"""openbot-wh-relay — รับ POST จาก container (172.23.0.1:8787) แล้ว sign Svix ส่งต่อ webhook ของ OpenBot
เส้นทาง: POST /copy → content-copy webhook
bind เฉพาะ 172.23.0.1 (docker bridge — ไม่เปิดสู่อินเทอร์เน็ต)
"""
import json, os, re, time, uuid, base64, hashlib, hmac, urllib.request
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

BIND = ("172.23.0.1", 8787)
ROUTES = {
    "/copy": {
        "url": "https://signal.openbot.run/v1/webhooks/1234d51b-ef50-43a8-9d7d-dac220fe21c9/__WEBHOOK_SECRET__",
        "source": "openbot-relay",
    }
}

for _v in ROUTES.values():
    _v["url"] = _fill_webhook_secret(_v["url"])
def forward(path, data_in):
    """🆕 19 ธ.ค.: ยิง plain JSON แบบ pipeline-bridge (bridge พิสูจน์แล้วว่า endpoint รับ plain)
    เดิม sign Svix — secret ฝั่ง OpenBot ถูกหมุน 17 ธ.ค. → ลายเซ็นเก่าโดน 401 ตลอด"""
    r = ROUTES[path]
    body = {"source": r["source"], "data": data_in, "ts": int(time.time())}
    if isinstance(data_in, dict) and data_in.get("contentId"):
        body.update({"contentId": data_in.get("contentId"), "status": data_in.get("status", ""),
                     "eventId": data_in.get("eventId") or f"{data_in.get('contentId')}:{data_in.get('status','')}"})
    payload = json.dumps(body, ensure_ascii=False)
    req = urllib.request.Request(r["url"], data=payload.encode("utf-8"), method="POST", headers={
        "Content-Type": "application/json"})
    resp = urllib.request.urlopen(req, timeout=30)
    return resp.status

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        path = self.path.rstrip("/")
        if path not in ROUTES:
            self.send_response(404); self.end_headers(); self.wfile.write(b"unknown route"); return
        n = int(self.headers.get("Content-Length", 0) or 0)
        raw = self.rfile.read(n).decode("utf-8") if n else "{}"
        try:
            data_in = json.loads(raw)
        except Exception:
            data_in = {"note": raw}
        try:
            status = forward(path, data_in)
            self.send_response(200); self.end_headers()
            self.wfile.write(json.dumps({"relayed": True, "upstream": status}).encode())
            print(f"[relay] {path} -> upstream {status} ok", flush=True)
        except Exception as e:
            self.send_response(502); self.end_headers()
            self.wfile.write(str(e).encode()[:200])
            print(f"[relay] {path} FAILED: {e}", flush=True)
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    print(f"[relay] listening on {BIND} routes={list(ROUTES)}", flush=True)
    HTTPServer(BIND, H).serve_forever()
